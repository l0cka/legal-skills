#!/usr/bin/env python3

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def stage_plugin(plugin_name: str, destination: Path, root: Path = ROOT) -> Path:
    plugin_src = root / "plugins" / plugin_name
    evals_src = root / "evals" / plugin_name
    if not plugin_src.is_dir():
        raise FileNotFoundError(f"missing plugin directory: {plugin_src}")
    if not evals_src.is_dir():
        raise FileNotFoundError(f"missing evals directory: {evals_src}")
    staged = destination / plugin_name
    shutil.copytree(
        plugin_src,
        staged,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "results"),
    )
    shutil.copytree(
        evals_src,
        staged / "evals",
        ignore=shutil.ignore_patterns("results"),
    )
    return staged


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--plugin", default="legal-skills")
    parser.add_argument("--stage-dir")
    parser.add_argument("--stage-only", action="store_true")
    parser.add_argument("eval_args", nargs=argparse.REMAINDER)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    extra = list(args.eval_args)
    if extra and extra[0] == "--":
        extra = extra[1:]

    if args.stage_only:
        target = Path(args.stage_dir).resolve() if args.stage_dir else Path(tempfile.mkdtemp(prefix="legal-skills-eval-"))
        target.mkdir(parents=True, exist_ok=True)
        staged = stage_plugin(args.plugin, target)
        print(staged)
        return 0

    with tempfile.TemporaryDirectory(prefix="legal-skills-eval-") as tmp:
        staged = stage_plugin(args.plugin, Path(tmp))
        cmd = ["claude", "plugin", "eval", str(staged), *extra]
        result = subprocess.run(cmd, check=False)
        return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
