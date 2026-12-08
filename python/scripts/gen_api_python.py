#!/usr/bin/env python3
"""Generate the mkdocstrings fragment for the Python API reference.

Lists every top-level module and package under src/ as a `::: identifier`
block. Run from python/; writes ../.generated/api-python.md.
"""

from pathlib import Path

SRC = Path("src")
OUT = Path("../.generated/api-python.md")


def module_block(name: str, is_package: bool) -> str:
    """Render one `:::` block, with submodules shown for packages."""
    if not is_package:
        return f"::: {name}"
    return f"::: {name}\n    options:\n      show_submodules: true"


def main() -> int:
    """Write the fragment and return an exit code."""
    blocks = []
    if SRC.is_dir():
        for entry in sorted(SRC.iterdir()):
            if entry.is_dir() and (entry / "__init__.py").exists():
                blocks.append(module_block(entry.name, is_package=True))
            elif entry.is_file() and entry.suffix == ".py" and entry.stem != "__init__":
                blocks.append(module_block(entry.stem, is_package=False))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n\n".join(blocks) + ("\n" if blocks else ""))
    print(f"Wrote {len(blocks)} entries to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
