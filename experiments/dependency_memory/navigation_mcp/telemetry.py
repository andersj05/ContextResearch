"""Exclusive local source-tool journal; no model or network operations.

A recorded response was produced by the server, not necessarily received by
the model. Native-client response events must be matched separately. Hash links
detect accidental edits; they do not authenticate the process or the author.
"""
import hashlib
import json
import os
from pathlib import Path
import threading
import time
import uuid


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(',', ':'), allow_nan=False).encode('utf-8')


class JournalUnavailable(RuntimeError):
    pass


class Journal:
    @classmethod
    def in_directory(cls, directory, metadata, *, max_bytes=128 * 1024 * 1024):
        directory = Path(directory).resolve(strict=True)
        if not directory.is_dir():
            raise ValueError('Journal directory must already exist')
        instance = uuid.uuid4().hex
        return cls(directory / f'server-{os.getpid()}-{instance}.jsonl',
                   {**metadata, 'server_instance_id': instance, 'pid': os.getpid()},
                   max_bytes=max_bytes)

    def __init__(self, path, metadata, *, max_bytes=128 * 1024 * 1024):
        if type(max_bytes) is not int or max_bytes < 1024:
            raise ValueError('Journal allowance must be at least 1024 bytes')
        self.path = Path(path)
        self.started = time.perf_counter_ns()
        self.max_bytes, self.bytes_written = max_bytes, 0
        self.sequence, self.requests = 0, 0
        self.previous, self.failed = '0' * 64, False
        self._lock = threading.RLock()
        self._stream = self.path.open('xb')
        try:
            self._append('start', metadata=metadata,
                         schema='source-tool-journal-v1')
        except BaseException:
            self._stream.close()
            raise

    def _ready(self):
        if self.failed or self._stream.closed:
            raise JournalUnavailable('Source-tool journal is unavailable; stop the instrumented session')

    def _append(self, kind, **payload):
        self._ready()
        try:
            record = dict(kind=kind, sequence=self.sequence,
                          previous_sha256=self.previous,
                          elapsed_ns=time.perf_counter_ns() - self.started,
                          utc_ns=time.time_ns(), **payload)
            record['record_sha256'] = hashlib.sha256(encoded(record)).hexdigest()
            raw = encoded(record) + b'\n'
            if self.bytes_written + len(raw) > self.max_bytes:
                raise OSError('Source-tool journal byte allowance exhausted')
            if self._stream.write(raw) != len(raw):
                raise OSError('Incomplete source-tool journal write')
            self._stream.flush()
            os.fsync(self._stream.fileno())
            self.bytes_written += len(raw)
            self.sequence += 1
            self.previous = record['record_sha256']
        except Exception as exc:
            self.failed = True
            raise JournalUnavailable('Could not retain source-tool evidence; stop the instrumented session') from exc

    def invoke(self, backend, command, args, kwargs):
        if command not in ('code_map', 'code_read', 'code_state'):
            raise ValueError('Unsupported source operation')
        # The lock covers observation, backend ledger changes and both records.
        # A failed journal prevents any later backend invocation.
        with self._lock:
            self._ready()
            identity = self.requests
            self._append('request', request_id=identity, command=command,
                         arguments={'positional': list(args), 'keyword': kwargs})
            self.requests += 1
            started = time.perf_counter_ns()
            try:
                emission = getattr(backend, command)(*args, **kwargs)
            except Exception as exc:
                self._append('error', request_id=identity,
                             operation_ns=time.perf_counter_ns() - started,
                             exception_type=type(exc).__name__, message=str(exc))
                raise
            self._append('response', request_id=identity,
                         operation_ns=time.perf_counter_ns() - started,
                         packet=emission.text, receipt=emission.receipt)
            return emission

    def close(self):
        with self._lock:
            if self._stream.closed:
                return
            try:
                if not self.failed:
                    self._append('close', requests=self.requests)
            finally:
                self._stream.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


class RecordedSourceTools:
    """Keep the source backend and successful response text unchanged."""
    def __init__(self, backend, journal):
        self.backend, self.journal = backend, journal

    def code_map(self, *args, **kwargs):
        return self.journal.invoke(self.backend, 'code_map', args, kwargs)

    def code_read(self, *args, **kwargs):
        return self.journal.invoke(self.backend, 'code_read', args, kwargs)

    def code_state(self, *args, **kwargs):
        return self.journal.invoke(self.backend, 'code_state', args, kwargs)


def inspect(path):
    """Check ordering, matched requests and exact response-byte bindings."""
    records = [json.loads(line) for line in Path(path).read_text(encoding='utf-8').splitlines()]
    if not records or records[0].get('kind') != 'start':
        raise ValueError('Missing journal header')
    previous, pending, requests, responses, errors = '0' * 64, set(), 0, 0, 0
    closed = False
    for sequence, record in enumerate(records):
        if closed or record.get('sequence') != sequence or record.get('previous_sha256') != previous:
            raise ValueError('Journal ordering or hash link differs')
        check = dict(record)
        observed = check.pop('record_sha256')
        if hashlib.sha256(encoded(check)).hexdigest() != observed:
            raise ValueError('Journal record hash differs')
        previous = observed
        kind = record['kind']
        if kind == 'request':
            if record['request_id'] != requests or pending:
                raise ValueError('Journal requests are not serialized')
            pending.add(requests)
            requests += 1
        elif kind in ('response', 'error'):
            if record['request_id'] not in pending:
                raise ValueError('Unmatched journal result')
            pending.remove(record['request_id'])
            if kind == 'response':
                raw, receipt = record['packet'].encode('utf-8'), record['receipt']
                packet = json.loads(record['packet'])
                if (receipt['packet_sha256'] != hashlib.sha256(raw).hexdigest()
                        or receipt['packet_bytes'] != len(raw)
                        or packet['response_bytes'] != len(raw)):
                    raise ValueError('Journal response does not match its byte receipt')
                responses += 1
            else:
                errors += 1
        elif kind == 'close':
            if pending or record['requests'] != requests:
                raise ValueError('Journal closed with incomplete accounting')
            closed = True
        elif kind != 'start' or sequence != 0:
            raise ValueError('Unknown journal record')
    return {'records': len(records), 'requests': requests, 'responses': responses,
            'errors': errors, 'pending_request_ids': sorted(pending),
            'gracefully_closed': closed,
            'all_started_requests_reconciled': not pending,
            'delivery_verified': False}
