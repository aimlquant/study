"""Check registry TOML and scan tracked files for conflict markers."""

from pathlib import Path
import re
import subprocess
import sys
import tomllib


def main() -> int:
    failed = False
    registries = sorted(Path("agent-support").glob("*.toml"))
    for path in registries:
        source = path.read_text(encoding="utf-8")
        try:
            tomllib.loads(source)
        except tomllib.TOMLDecodeError as exc:
            location = re.search(r"\(at line (\d+), column \d+\)$", str(exc))
            line = location[1] if location else source.count("\n") + 1
            print(f"{path}:{line}: {exc}", file=sys.stderr)
            failed = True

    markers = subprocess.run(
        ["git", "grep", "-I", "-nE", "^(<<<<<<<|>>>>>>>)( |$)"],
        stdout=subprocess.PIPE,
        text=True,
        check=False,
    )
    if markers.returncode not in (0, 1):
        return markers.returncode
    if markers.returncode == 0:
        print(markers.stdout, end="", file=sys.stderr)
        failed = True
    if failed:
        return 1
    print(f"{len(registries)} TOML files parsed, no conflict markers.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
