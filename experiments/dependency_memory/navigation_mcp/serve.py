"""Expose fixed local source policies over SDK-managed MCP stdio."""
import argparse
from typing import Annotated, Literal

from .adapter import MODES, SourceTools


def create_server(root, mode='bundle', *, enable_state=False, journal=None):
    # Optional dependency: ordinary repository tests can use adapter.py alone.
    from mcp.server.fastmcp import FastMCP
    from mcp.types import CallToolResult, TextContent, ToolAnnotations
    from pydantic import Field

    Text = Annotated[str, Field(strict=True, max_length=8192)]
    Target = Annotated[str, Field(strict=True, min_length=1, max_length=4096)]
    Targets = Annotated[list[Target], Field(min_length=1, max_length=12)]
    Offset = Annotated[int, Field(strict=True, ge=0, le=2_000_000)]
    ByteBudget = Annotated[int, Field(strict=True, ge=1200, le=2_000_000)]
    StartLine = Annotated[int, Field(strict=True, ge=1, le=2_000_000)] | None
    Snapshot = Annotated[str, Field(strict=True, pattern='^[0-9a-f]{64}$')] | None

    backend = SourceTools(root, mode, enable_state=enable_state)
    if journal is not None:
        from .telemetry import RecordedSourceTools
        backend = RecordedSourceTools(backend, journal)
    server = FastMCP('Source navigation', instructions=(
        'Optional Python source navigation. Source remains available through '
        'ordinary reads. Use code_map identifiers with code_read. Packets report '
        'literal ranges, hashes, limits and continuations; static links may be '
        'incomplete. The server keeps an in-memory ledger of returned read ranges '
        'and invalidates changed file hashes. Ordinary reads are untracked. '
        'max_bytes limits UTF-8 inner JSON text, not MCP framing or model tokens. '
        'The root and source-selection policy are fixed at startup.'
    ))
    annotations = ToolAnnotations(readOnlyHint=True, destructiveHint=False,
        idempotentHint=False, openWorldHint=False)

    def response(emission):
        # One representation. Structured content would duplicate this JSON text
        # for clients that render both fields. SDK owns protocol serialization.
        return CallToolResult(content=[TextContent(type='text', text=emission.text)])

    @server.tool(annotations=annotations, structured_output=False)
    def code_map(query: Text = '', offset: Offset = 0, max_bytes: ByteBudget = 12000,
                 expected_snapshot: Snapshot = None):
        """Find Python definitions by lexical name/path/doc/body matches.

        Returns exact symbol identifiers for code_read. Follow next_offset to
        page. max_bytes is the inner JSON text budget (1200..2000000).
        expected_snapshot optionally rejects an obsolete indexed revision.
        """
        return response(backend.code_map(query, offset, max_bytes, expected_snapshot))

    @server.tool(annotations=annotations, structured_output=False)
    def code_read(targets: Targets, question: Text = '', max_bytes: ByteBudget = 12000,
                  start_line: StartLine = None, detail: Literal['auto', 'full'] = 'auto',
                  support: Literal['auto', 'none'] = 'auto', expected_snapshot: Snapshot = None):
        """Read one to twelve code_map identifiers with bounded supporting source.

        question describes the behavior being investigated. Source selection is
        fixed at startup; inspect view/gap/fallback labels. Follow next_start_line
        or increase max_bytes when a root does not fit. support=none omits
        supporting source. The byte budget covers inner JSON text only.
        """
        return response(backend.code_read(targets, question, max_bytes, start_line,
            detail, support, expected_snapshot))

    if enable_state:
        @server.tool(annotations=annotations, structured_output=False)
        def code_state(target: Target, offset: Offset = 0, max_bytes: ByteBudget = 12000,
                       expected_snapshot: Snapshot = None):
            """Find same-class methods referring directly to shared instance fields.

            Relationships are syntactic candidates, not complete dependencies.
            Access lines are not full method bodies; follow identifiers with
            code_read. Alias, inheritance and dynamic behavior remain unresolved.
            Page with next_offset; max_bytes covers inner JSON text only.
            """
            return response(backend.code_state(target, offset, max_bytes, expected_snapshot))

    return server


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True)
    parser.add_argument('--mode', choices=MODES, default='bundle')
    parser.add_argument('--enable-state', action='store_true')
    parser.add_argument('--stdio-loop', choices=('asyncio', 'blocking'), default='asyncio',
                        help='Blocking uses serial SDK-validated messages without a network-dependent event loop')
    recording = parser.add_mutually_exclusive_group()
    recording.add_argument('--journal', help='Exclusive evidence file outside the source root')
    recording.add_argument('--journal-directory', help='Existing external directory for one exclusive journal per server instance')
    args = parser.parse_args(argv)
    from contextlib import nullcontext
    from pathlib import Path
    from .telemetry import Journal
    root = Path(args.root).resolve(strict=True)
    record_path = args.journal or args.journal_directory
    if record_path and Path(record_path).resolve().is_relative_to(root):
        parser.error('The evidence journal must be outside the source root')
    metadata = {'root': str(root), 'mode': args.mode, 'state_enabled': args.enable_state}
    if args.journal_directory:
        context = Journal.in_directory(args.journal_directory, metadata)
    elif args.journal:
        context = Journal(args.journal, metadata)
    else:
        context = nullcontext(None)
    with context as journal:
        server = create_server(root, args.mode, enable_state=args.enable_state, journal=journal)
        if args.stdio_loop == 'blocking':
            from .blocking_stdio import run
            return run(server)
        server.run(transport='stdio')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
