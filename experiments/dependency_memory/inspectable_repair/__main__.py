"""Run `python -m experiments.dependency_memory.inspectable_repair --help`."""
import argparse
import json
from pathlib import Path

from . import client, runner


def main():
    parser = argparse.ArgumentParser(description="Inspectable repair lab: frozen tests and local replay")
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("preflight", help="Read-only account checks and unauthenticated client probes")
    p.add_argument("--output", type=Path, required=True)
    p = commands.add_parser("prepare", help="Freeze a new cohort; no model calls")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--preflight", type=Path)
    p.add_argument("--fixture", action="store_true")
    p.add_argument("--per-family", type=int)
    p.add_argument("--suite", choices=("repair-v1", "math-v1"), default="repair-v1")
    for name in ("run", "verify"):
        p = commands.add_parser(name)
        p.add_argument("--run", type=Path, required=True)
    p = commands.add_parser("serve", help="Open the localhost-only results dashboard")
    p.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.command == "preflight":
        result = client.preflight(runner.ROOT)
        runner.write_new(args.output, result)
        print(json.dumps({"passed": True, "output": str(args.output), "model_listed": result["model_listed"]}))
    elif args.command == "prepare":
        result = runner.prepare(args.output, checked=runner.read(args.preflight) if args.preflight else None,
                                fixture=args.fixture, per_family=args.per_family, suite=args.suite)
        print(json.dumps({"id": result["id"], "tasks": result["task_count"], "max_calls": result["max_calls"]}))
    elif args.command == "run":
        print(json.dumps(runner.run(args.run), indent=2))
    elif args.command == "verify":
        print(json.dumps(runner.verify(args.run), indent=2))
    elif args.command == "serve":
        from .server import serve
        serve(args.port)


if __name__ == "__main__":
    main()
