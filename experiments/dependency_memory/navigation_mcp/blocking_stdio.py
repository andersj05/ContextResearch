"""Serial MCP stdio for the pinned synchronous source tools, without an event loop.

Uses SDK 1.26.0 wire models and its registered argument models. The small
protocol surface is initialize, ping, tools/list and tools/call. No resources,
prompts, sampling, elicitation, progress, async tools or task execution are
advertised. Calls finish serially; a cancellation notification cannot interrupt
an executing call. The supervising client retains its process/time limits.
"""
from importlib.metadata import version
import json
import sys

from mcp import types
from mcp.shared.version import SUPPORTED_PROTOCOL_VERSIONS
from pydantic import ValidationError

MAX_REQUEST_BYTES = 1024 * 1024


def error(identity, code, message):
    return {'jsonrpc': '2.0', 'id': identity,
            'error': {'code': code, 'message': message}}


def result(identity, value):
    return {'jsonrpc': '2.0', 'id': identity,
            'result': value.model_dump(mode='json', by_alias=True, exclude_none=True)}


class Session:
    def __init__(self, server):
        if version('mcp') != '1.26.0':
            raise RuntimeError('Blocking stdio requires the qualified MCP SDK 1.26.0')
        # Private SDK registration metadata is deliberately version-pinned.
        registered = server._tool_manager.list_tools()
        if any(tool.is_async or tool.context_kwarg for tool in registered):
            raise ValueError('Blocking source transport accepts synchronous context-free tools only')
        self.tools = {tool.name: tool for tool in registered}
        self.instructions = server.instructions
        self.initialized = self.ready = False

    def handle(self, message):
        if not isinstance(message, dict) or message.get('jsonrpc') != '2.0':
            return error(None, -32600, 'Invalid JSON-RPC request')
        identity = message.get('id')
        notification = 'id' not in message
        if not notification and type(identity) not in (str, int):
            return error(None, -32600, 'Request ID must be a string or integer')
        method, params = message.get('method'), message.get('params', {})
        if not isinstance(method, str) or not isinstance(params, dict):
            return None if notification else error(identity, -32600, 'Invalid request shape')
        if notification:
            if method == 'notifications/initialized' and self.initialized:
                self.ready = True
            # Unknown notifications receive no response. Calls are serialized,
            # so cancellation can only be read after the pending call finishes.
            return None
        try:
            if method == 'ping':
                return result(identity, types.EmptyResult())
            if method == 'initialize':
                if self.initialized:
                    return error(identity, -32600, 'Session already initialized')
                request = types.InitializeRequest.model_validate(message)
                proposed = request.params.protocolVersion
                selected = proposed if proposed in SUPPORTED_PROTOCOL_VERSIONS else types.LATEST_PROTOCOL_VERSION
                self.initialized = True
                return result(identity, types.InitializeResult(protocolVersion=selected,
                    capabilities=types.ServerCapabilities(tools=types.ToolsCapability(listChanged=False)),
                    serverInfo=types.Implementation(name='Source navigation', version='blocking-stdio-v1'),
                    instructions=self.instructions))
            if not self.ready:
                return error(identity, -32002, 'Initialize the session first')
            if method == 'tools/list':
                request = types.ListToolsRequest.model_validate(message)
                if request.params and request.params.cursor:
                    return error(identity, -32602, 'This fixed catalog has no continuation cursor')
                catalog = [types.Tool(name=t.name, title=t.title, description=t.description,
                    inputSchema=t.parameters, outputSchema=t.output_schema,
                    annotations=t.annotations, icons=t.icons, _meta=t.meta) for t in self.tools.values()]
                return result(identity, types.ListToolsResult(tools=catalog))
            if method == 'tools/call':
                request = types.CallToolRequest.model_validate(message)
                tool = self.tools.get(request.params.name)
                if tool is None:
                    return error(identity, -32602, 'Unknown source tool')
                if getattr(request.params, 'task', None) is not None:
                    return error(identity, -32602, 'Task execution is not supported')
                try:
                    metadata = tool.fn_metadata
                    arguments = metadata.arg_model.model_validate(
                        metadata.pre_parse_json(request.params.arguments or {})).model_dump_one_level()
                    response = tool.fn(**arguments)
                    if not isinstance(response, types.CallToolResult):
                        raise TypeError('Source tool must return CallToolResult')
                except Exception as exc:
                    response = types.CallToolResult(isError=True,
                        content=[types.TextContent(type='text', text=f'Error executing tool {tool.name}: {exc}')])
                return result(identity, response)
            return error(identity, -32601, 'Method not found')
        except ValidationError:
            return error(identity, -32602, 'Invalid method parameters')


def strict_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError('Duplicate JSON key')
        value[key] = item
    return value


def nonfinite(_):
    raise ValueError('Nonfinite JSON number')


def run(server, incoming=None, outgoing=None):
    incoming = sys.stdin.buffer if incoming is None else incoming
    outgoing = sys.stdout.buffer if outgoing is None else outgoing
    session = Session(server)
    while raw := incoming.readline(MAX_REQUEST_BYTES + 1):
        oversized = len(raw) > MAX_REQUEST_BYTES
        if oversized:
            response = error(None, -32600, 'MCP request exceeds the byte limit; closing input')
        else:
            try:
                message = json.loads(raw.decode('utf-8'), object_pairs_hook=strict_object,
                                     parse_constant=nonfinite)
                response = session.handle(message)
            except (ValueError, UnicodeError):
                response = error(None, -32700, 'Invalid UTF-8 JSON message')
        if response is not None:
            outgoing.write(json.dumps(response, ensure_ascii=False, allow_nan=False,
                separators=(',', ':')).encode('utf-8') + b'\n')
            outgoing.flush()
        if oversized:
            return 2
    return 0
