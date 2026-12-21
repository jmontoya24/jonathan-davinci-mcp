"""Command line for the MCP server and the Resolve link installer."""

from __future__ import annotations

import json
import sys

from jonathan_davinci_mcp.install import doctor, install_bridge
from jonathan_davinci_mcp.server import run


def main(argv: list[str] | None = None) -> None:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        run()
        return
    command = args[0]
    if command in {"-h", "--help", "help"}:
        print(
            "jonathan-davinci-mcp\n"
            "  (no arguments)     start the MCP server on stdio\n"
            "  install-bridge     copy the in-app links into Resolve's Scripts folder\n"
            "  doctor             print local setup status\n"
            "  tools              print tool names grouped by area\n",
            file=sys.stderr,
        )
        return
    if command == "install-bridge":
        print(json.dumps(install_bridge(), indent=2))
        return
    if command == "doctor":
        print(json.dumps(doctor(), indent=2))
        return
    if command == "tools":
        from jonathan_davinci_mcp.registry import grouped_names

        print(json.dumps(grouped_names(), indent=2))
        return
    print(f"Unknown command: {command}", file=sys.stderr)
    raise SystemExit(2)


if __name__ == "__main__":
    main()
