#!/usr/bin/env python3
"""Build the current portfolio into dist/ without changing source HTML."""
import argparse
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys


def build(source):
    source = source.resolve()
    template = source / "build.py"
    if not template.is_file() or template.is_symlink():
        raise ValueError("Source must contain a regular build.py file.")

    # Import templates without invoking their main(), which rewrites source HTML.
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("portfolio_templates", template)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    pages = {
        "index.html": module.build_home(),
        "work.html": module.build_work(),
        "contact.html": module.build_contact(),
        "resume.html": module.build_resume(),
    }
    pages["404.html"] = module.build_404()
    for slug, case in module.CASES.items():
        if not isinstance(slug, str) or not slug or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in slug):
            raise ValueError("Case-study slugs must contain only lowercase letters, digits, and hyphens.")
        pages[f"work/{slug}.html"] = module.build_case(slug, case)

    assets = [source / "assets" / name for name in ("css", "js", "img")]
    for folder in assets:
        if not folder.is_dir() or folder.is_symlink():
            raise ValueError(f"Missing or unsafe asset directory: {folder}")
        if any(path.is_symlink() for path in folder.rglob("*")):
            raise ValueError(f"Symlinked assets are not supported: {folder}")

    # No configurable output: only this project's real dist/ may be removed.
    output = source / "dist"
    if output.is_symlink() or output.resolve().parent != source or output.name != "dist":
        raise ValueError("Refusing to replace an unsafe dist path.")
    if output.exists():
        if not output.is_dir():
            raise ValueError("dist exists and is not a directory.")
        shutil.rmtree(output)
    output.mkdir()
    for relative, content in pages.items():
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")
    for folder in assets:
        shutil.copytree(folder, output / "assets" / folder.name)
    for name, text in module.side_files().items():
        (output / name).write_text(text, encoding="utf-8")
    print(f"Built {len(pages)} pages into {output}", flush=True)
    subprocess.run([
        sys.executable, str(Path(__file__).with_name("check_site.py")),
        "--site", str(output),
    ], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        build(args.source)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Build failed: {error}\n")


if __name__ == "__main__":
    main()
