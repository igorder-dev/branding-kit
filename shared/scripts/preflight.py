#!/usr/bin/env python3
"""Preflight checks for the NORTHSTAR Codex brand-agency harness."""

from __future__ import annotations

import argparse
import ast
import importlib.util
import io
import json
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

REQUIRED_FILES = [
    "AGENTS.md",
    "README.md",
    "requirements.txt",
    "agents/intake-strategist.md",
    "agents/market-researcher.md",
    "agents/brand-strategist.md",
    "agents/creative-director.md",
    "agents/designer.md",
    "agents/copywriter.md",
    "agents/content-critic.md",
    "agents/visual-critic.md",
    "agents/pdf-producer.md",
    "shared/contracts.md",
    "shared/config/agency-config.json",
    "shared/scripts/build_pdf.py",
    "shared/templates/brand-book.html.j2",
    "shared/skills/imagegen/INTERFACE.md",
]

REQUIRED_CONFIG = {
    ("concurrency", "max_child_agents"): 3,
    ("counts", "strategy_territories"): 3,
    ("counts", "directions"): 3,
    ("counts", "name_candidates_per_territory"): 5,
    ("critique", "pass_threshold"): 4.0,
    ("critique", "max_auto_revision_cycles"): 2,
    ("research", "min_sources"): 8,
}

OPTIONAL_PYTHON_DEPS = ["jinja2", "weasyprint", "pdf2image", "PIL"]


def check(condition: bool, ok: str, fail: str, failures: list[str]) -> None:
    if condition:
        print(f"OK   {ok}")
    else:
        print(f"FAIL {fail}")
        failures.append(fail)


def run(cmd: list[str], timeout: int = 30) -> tuple[int, str]:
    try:
        result = subprocess.run(
            cmd,
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=timeout,
        )
    except Exception as exc:  # pragma: no cover - defensive CLI check
        return 1, str(exc)
    output = (result.stdout + result.stderr).strip()
    return result.returncode, output


def executable(name: str) -> str | None:
    """Resolve Windows .cmd shims before extensionless WindowsApps shims."""
    if sys.platform.startswith("win"):
        return shutil.which(f"{name}.cmd") or shutil.which(f"{name}.exe") or shutil.which(name)
    return shutil.which(name)


def find_chromium() -> str | None:
    for name in ["chromium", "chromium-browser", "google-chrome", "chrome", "msedge"]:
        found = executable(name)
        if found:
            return found
    if sys.platform.startswith("win"):
        candidates = [
            Path.home() / "AppData/Local/Google/Chrome/Application/chrome.exe",
            Path.home() / "AppData/Local/Microsoft/Edge/Application/msedge.exe",
            Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
            Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
            Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
            Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        ]
        for candidate in candidates:
            if candidate.exists():
                return str(candidate)
    return None


def weasyprint_works() -> bool:
    try:
        from weasyprint import HTML  # type: ignore

        HTML(string="<html><body><p>ok</p></body></html>").write_pdf(io.BytesIO())
        return True
    except Exception:
        return False


def load_config(failures: list[str]) -> dict:
    path = ROOT / "shared/config/agency-config.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        failures.append(f"config is not valid JSON: {exc}")
        print(f"FAIL config is not valid JSON: {exc}")
        return {}


def nested_get(data: dict, keys: tuple[str, str]) -> object:
    value: object = data
    for key in keys:
        if not isinstance(value, dict):
            return None
        value = value.get(key)
    return value


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--skip-codex",
        action="store_true",
        help="Do not check the npm Codex CLI.",
    )
    args = parser.parse_args()

    failures: list[str] = []

    print(f"Preflight root: {ROOT}")

    for rel in REQUIRED_FILES:
        path = ROOT / rel
        check(path.exists(), f"found {rel}", f"missing {rel}", failures)

    config = load_config(failures)
    if config:
        for keys, expected in REQUIRED_CONFIG.items():
            actual = nested_get(config, keys)
            label = ".".join(keys)
            check(actual == expected, f"{label} = {expected}", f"{label} expected {expected}, got {actual}", failures)

        template = str(nested_get(config, ("dispatch", "command_template")) or "")
        check(
            "--full-auto" not in template and "npx --yes @openai/codex exec" in template,
            "dispatch command uses current npm Codex CLI syntax",
            "dispatch command must use current npm Codex CLI syntax and must not use deprecated --full-auto",
            failures,
        )

    imagegen_interface = ROOT / "shared/skills/imagegen/INTERFACE.md"
    if imagegen_interface.exists():
        text = imagegen_interface.read_text(encoding="utf-8")
        check(
            "PLACEHOLDER" not in text and "fake local `imagegen`" in text,
            "imagegen interface is Codex-skill based, not a placeholder binary",
            "imagegen interface still looks placeholder-based",
            failures,
        )

    build_pdf = ROOT / "shared/scripts/build_pdf.py"
    if build_pdf.exists():
        try:
            ast.parse(build_pdf.read_text(encoding="utf-8"))
            print("OK   build_pdf.py parses")
        except SyntaxError as exc:
            failures.append(f"build_pdf.py syntax error: {exc}")
            print(f"FAIL build_pdf.py syntax error: {exc}")

    for dep in OPTIONAL_PYTHON_DEPS:
        check(
            importlib.util.find_spec(dep) is not None,
            f"python dependency importable: {dep}",
            f"optional python dependency not installed: {dep}",
            failures,
        )

    renderer_ok = find_chromium() is not None or weasyprint_works()
    check(
        renderer_ok,
        "usable PDF renderer available",
        "no usable PDF renderer found: install WeasyPrint native deps or Chrome/Edge/Chromium",
        failures,
    )

    check(executable("npm") is not None, "npm available", "npm is not on PATH", failures)
    npx = executable("npx")
    if not args.skip_codex and npx:
        code, output = run([npx, "--yes", "@openai/codex", "--version"], timeout=120)
        check(code == 0 and "codex-cli" in output, f"Codex CLI available: {output}", f"Codex CLI check failed: {output}", failures)
    elif not args.skip_codex:
        failures.append("npx is not on PATH")
        print("FAIL npx is not on PATH")

    if failures:
        print(json.dumps({"status": "failed", "failures": failures}, indent=2))
        return 1

    print(json.dumps({"status": "ok"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
