"""Study entry point: expose the frozen policy without cross-arm overrides."""
import json
import sys


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if any(arg.partition('=')[0] != '--' and arg.startswith('--')
           and '--mode'.startswith(arg.partition('=')[0]) for arg in args):
        print(json.dumps({'error': 'The configured policy is fixed; --mode is unavailable.'}))
        return 2
    from engine import main as engine_main
    return engine_main(args)


if __name__ == '__main__':
    raise SystemExit(main())
