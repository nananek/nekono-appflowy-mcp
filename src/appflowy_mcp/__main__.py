import sys

from . import mcp


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "login":
        from .login import main as login_main

        sys.exit(login_main(sys.argv[2:]))
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
