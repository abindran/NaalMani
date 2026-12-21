"""Tests for GitHub Actions CI/CD workflows and wrangler.jsonc."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path
from typing import Any

from tests.tags import publish

ROOT = Path(__file__).resolve().parents[1]
CI_WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"
DEPLOY_WORKFLOW = ROOT / ".github" / "workflows" / "deploy.yml"
WRANGLER = ROOT / "wrangler.jsonc"
PYPROJECT = ROOT / "pyproject.toml"


class CicdWorkflowTests(unittest.TestCase):
    """REQ-CICD coverage for workflows and wrangler config."""


def _strip_jsonc(text: str) -> str:
    without_block = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    lines: list[str] = []
    for line in without_block.splitlines():
        if "//" in line:
            in_string = False
            out: list[str] = []
            i = 0
            while i < len(line):
                ch = line[i]
                if ch == '"' and (i == 0 or line[i - 1] != "\\"):
                    in_string = not in_string
                if not in_string and line[i : i + 2] == "//":
                    break
                out.append(ch)
                i += 1
            lines.append("".join(out))
        else:
            lines.append(line)
    return "\n".join(lines)


def _load_wrangler() -> dict[str, Any]:
    return json.loads(_strip_jsonc(WRANGLER.read_text(encoding="utf-8")))


def _parse_scalar(raw: str) -> Any:
    value = raw.strip()
    if value == "":
        return None
    if value[0] in "\"'" and value[-1] == value[0]:
        return value[1:-1]
    if value in {"true", "false"}:
        return value == "true"
    if value == "null":
        return None
    if re.fullmatch(r"-?\d+", value):
        return int(value)
    return value


def _parse_workflow_yaml(text: str) -> dict[str, Any]:
    """Parse the indented YAML subset used by the CI/CD workflows."""

    raw_lines = text.splitlines()

    def line_indent(raw: str) -> int:
        return len(raw) - len(raw.lstrip(" "))

    def is_ignored(raw: str) -> bool:
        return (not raw.strip()) or raw.lstrip().startswith("#")

    def read_block_scalar(start: int, parent_indent: int) -> tuple[str, int]:
        chunks: list[str] = []
        index = start
        while index < len(raw_lines):
            raw = raw_lines[index]
            if is_ignored(raw):
                if chunks:
                    chunks.append("")
                index += 1
                continue
            indent = line_indent(raw)
            if indent <= parent_indent:
                break
            chunks.append(raw[parent_indent + 2 :])
            index += 1
        while chunks and chunks[-1] == "":
            chunks.pop()
        return "\n".join(chunks), index

    def parse_value(rest: str, index: int, key_indent: int) -> tuple[Any, int]:
        if rest in {"|", ">"}:
            return read_block_scalar(index, key_indent)
        if rest:
            return _parse_scalar(rest), index
        return parse_block(index, key_indent + 2)

    def parse_block(index: int, indent: int) -> tuple[Any, int]:
        while index < len(raw_lines) and is_ignored(raw_lines[index]):
            index += 1
        if index >= len(raw_lines):
            return {}, index
        if line_indent(raw_lines[index]) < indent:
            return {}, index
        content = raw_lines[index].lstrip(" ")
        if content.startswith("- "):
            items: list[Any] = []
            while index < len(raw_lines):
                while index < len(raw_lines) and is_ignored(raw_lines[index]):
                    index += 1
                if index >= len(raw_lines):
                    break
                raw = raw_lines[index]
                if line_indent(raw) != indent or not raw.lstrip(" ").startswith("- "):
                    break
                item_text = raw.lstrip(" ")[2:].strip()
                index += 1
                if item_text == "":
                    value, index = parse_block(index, indent + 2)
                    items.append(value)
                    continue
                if ":" in item_text and not item_text.startswith("{"):
                    key, _, rest = item_text.partition(":")
                    mapping: dict[str, Any] = {}
                    value, index = parse_value(rest.strip(), index, indent)
                    mapping[key.strip()] = value
                    while index < len(raw_lines):
                        while index < len(raw_lines) and is_ignored(raw_lines[index]):
                            index += 1
                        if index >= len(raw_lines):
                            break
                        child_raw = raw_lines[index]
                        child_indent = line_indent(child_raw)
                        child_line = child_raw.lstrip(" ")
                        if child_indent < indent + 2 or child_line.startswith("- "):
                            break
                        if ":" not in child_line:
                            raise ValueError(f"expected mapping entry: {child_line!r}")
                        child_key, _, child_rest = child_line.partition(":")
                        index += 1
                        child_value, index = parse_value(child_rest.strip(), index, child_indent)
                        mapping[child_key.strip()] = child_value
                    items.append(mapping)
                else:
                    items.append(_parse_scalar(item_text))
            return items, index

        mapping: dict[str, Any] = {}
        while index < len(raw_lines):
            while index < len(raw_lines) and is_ignored(raw_lines[index]):
                index += 1
            if index >= len(raw_lines):
                break
            raw = raw_lines[index]
            if line_indent(raw) != indent:
                break
            line = raw.lstrip(" ")
            if line.startswith("- "):
                break
            if ":" not in line:
                raise ValueError(f"expected key: value, got {line!r}")
            key, _, rest = line.partition(":")
            index += 1
            value, index = parse_value(rest.strip(), index, indent)
            mapping[key.strip()] = value
        return mapping, index

    document, end = parse_block(0, 0)
    while end < len(raw_lines) and is_ignored(raw_lines[end]):
        end += 1
    if end != len(raw_lines):
        raise ValueError(f"unparsed workflow YAML content remains: {raw_lines[end]!r}")
    if not isinstance(document, dict):
        raise ValueError("workflow root must be a mapping")
    return document


def _workflow_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _load_workflow(path: Path) -> dict[str, Any]:
    return _parse_workflow_yaml(_workflow_text(path))


def _collect_run_commands(node: Any) -> list[str]:
    commands: list[str] = []
    if isinstance(node, dict):
        if "run" in node and isinstance(node["run"], str):
            commands.append(node["run"])
        for value in node.values():
            commands.extend(_collect_run_commands(value))
    elif isinstance(node, list):
        for item in node:
            commands.extend(_collect_run_commands(item))
    return commands


def _collect_uses(node: Any) -> list[str]:
    uses: list[str] = []
    if isinstance(node, dict):
        if "uses" in node and isinstance(node["uses"], str):
            uses.append(node["uses"])
        for value in node.values():
            uses.extend(_collect_uses(value))
    elif isinstance(node, list):
        for item in node:
            uses.extend(_collect_uses(item))
    return uses


def ci_workflow_exists_and_parses(test: unittest.TestCase) -> None:
    test.assertTrue(CI_WORKFLOW.is_file())
    data = _load_workflow(CI_WORKFLOW)
    test.assertIn("on", data)
    test.assertIn("jobs", data)


def ci_triggers_permissions_and_concurrency(test: unittest.TestCase) -> None:
    data = _load_workflow(CI_WORKFLOW)
    on = data["on"]
    test.assertIn("pull_request", on)
    test.assertEqual(on["pull_request"]["branches"], ["main"])
    test.assertIn("push", on)
    test.assertEqual(on["push"]["branches"], ["main"])
    test.assertIn("workflow_dispatch", on)
    test.assertEqual(data["permissions"]["contents"], "read")
    concurrency = data["concurrency"]
    test.assertEqual(
        concurrency["group"],
        "${{ github.workflow }}-${{ github.ref }}",
    )
    test.assertEqual(
        concurrency["cancel-in-progress"],
        "${{ github.ref != 'refs/heads/main' }}",
    )


def ci_python_and_design_commands(test: unittest.TestCase) -> None:
    data = _load_workflow(CI_WORKFLOW)
    jobs = data["jobs"]
    test.assertIn("python-checks", jobs)
    test.assertIn("design-lint", jobs)
    test.assertEqual(jobs["python-checks"]["runs-on"], "ubuntu-latest")
    test.assertEqual(jobs["design-lint"]["runs-on"], "ubuntu-latest")
    commands = _collect_run_commands(jobs)
    joined = "\n".join(commands)
    test.assertIn('pip install -e ".[dev]"', joined)
    test.assertIn("ruff check naalmani tests", joined)
    test.assertIn("python3 -m unittest discover -s tests -v", joined)
    test.assertIn(
        "npx --yes @google/design.md lint SDD/design/DESIGN.md",
        joined,
    )
    pyproject = PYPROJECT.read_text(encoding="utf-8")
    test.assertIn("ruff==0.8.6", pyproject)
    test.assertIn("[project.optional-dependencies]", pyproject)
    test.assertRegex(pyproject, r"requires-python\s*=\s*\">=3\.11\"")
    setup = jobs["python-checks"]["steps"]
    python_setup = next(step for step in setup if step.get("uses", "").startswith("actions/setup-python@"))
    version = str(python_setup["with"]["python-version"])
    test.assertTrue(version.startswith("3.1"))
    node_setup = next(
        step
        for step in jobs["design-lint"]["steps"]
        if step.get("uses", "").startswith("actions/setup-node@")
    )
    test.assertEqual(node_setup["with"]["node-version"], "lts/*")


def deploy_workflow_exists_and_parses(test: unittest.TestCase) -> None:
    test.assertTrue(DEPLOY_WORKFLOW.is_file())
    data = _load_workflow(DEPLOY_WORKFLOW)
    test.assertIn("on", data)
    test.assertIn("jobs", data)


def deploy_triggers_permissions_and_concurrency(test: unittest.TestCase) -> None:
    data = _load_workflow(DEPLOY_WORKFLOW)
    on = data["on"]
    test.assertIn("push", on)
    test.assertEqual(on["push"]["branches"], ["main"])
    test.assertEqual(
        on["push"]["paths"],
        ["web/**", "wrangler.jsonc", ".github/workflows/deploy.yml"],
    )
    test.assertIn("workflow_dispatch", on)
    test.assertEqual(data["permissions"]["contents"], "read")
    concurrency = data["concurrency"]
    test.assertEqual(concurrency["group"], "deploy-production")
    test.assertIs(concurrency["cancel-in-progress"], False)


def deploy_wrangler_guard_and_smoke(test: unittest.TestCase) -> None:
    text = _workflow_text(DEPLOY_WORKFLOW)
    data = _load_workflow(DEPLOY_WORKFLOW)
    uses = _collect_uses(data)
    test.assertTrue(any(item.startswith("cloudflare/wrangler-action@v3") for item in uses))
    wrangler_steps = [
        step
        for job in data["jobs"].values()
        for step in job.get("steps", [])
        if isinstance(step, dict)
        and str(step.get("uses", "")).startswith("cloudflare/wrangler-action@v3")
    ]
    test.assertTrue(wrangler_steps)
    wrangler_version = str(wrangler_steps[0]["with"]["wranglerVersion"])
    test.assertRegex(
        wrangler_version,
        r"^(?:4|4\.\d+(?:\.\d+)?)$",
        msg=f"expected Wrangler v4 pin, got {wrangler_version!r}",
    )
    commands = "\n".join(_collect_run_commands(data))
    test.assertIn("CLOUDFLARE_API_TOKEN", commands)
    test.assertIn("CLOUDFLARE_ACCOUNT_ID", commands)
    test.assertIn("abindran/NaalMani", commands)
    test.assertIn("not configured on this fork", commands)
    for url in (
        "https://naalmani.uyil.org/",
        "https://naalmani.uyil.org/monthly/",
        "https://naalmani.uyil.org/sitemap.xml",
        "https://naalmani.uyil.org/downloads/naalmani-2027-monthly.pdf",
        "https://naalmani.uyil.org/feeds/naalmani-2027-holidays.ics",
        "https://naalmani.uyil.org/manifest.webmanifest",
        "https://naalmani.uyil.org/sw.js",
    ):
        test.assertIn(url, commands)
    test.assertIn("secrets.CLOUDFLARE_ACCOUNT_ID", text)
    test.assertIn("command: deploy", text)
    test.assertRegex(text, r'wranglerVersion:\s*["\']?(?:4|4\.\d+(?:\.\d+)?)["\']?')


def wrangler_jsonc_contract(test: unittest.TestCase) -> None:
    data = _load_wrangler()
    test.assertEqual(data["name"], "naalmani")
    test.assertEqual(data["compatibility_date"], "2026-12-18")
    assets = data["assets"]
    directory = str(assets["directory"]).removeprefix("./")
    test.assertEqual(directory, "web")
    test.assertEqual(assets["not_found_handling"], "404-page")
    routes = data["routes"]
    test.assertTrue(
        any(
            route.get("pattern") == "naalmani.uyil.org" and route.get("custom_domain") is True
            for route in routes
        )
    )


def project_docs_record_ci_and_deploy(test: unittest.TestCase) -> None:
    tech = (ROOT / "SDD" / "project" / "tech-stack.md").read_text(encoding="utf-8")
    git_skill = (ROOT / "SDD" / "_shared" / "skills" / "git" / "SKILL.md").read_text(encoding="utf-8")
    trace = (ROOT / "SDD" / "_shared" / "traceability.md").read_text(encoding="utf-8")
    bootstrap = (
        ROOT / "SDD" / "_shared" / "skills" / "bootstrap-harness" / "SKILL.md"
    ).read_text(encoding="utf-8")
    test.assertIn(".github/workflows/ci.yml", tech)
    test.assertIn(".github/workflows/deploy.yml", tech)
    test.assertIn('wranglerVersion: "4"', tech)
    test.assertIn("deploy.yml", git_skill)
    test.assertIn("ci.yml", git_skill)
    test.assertIn(".github/workflows/ci.yml", trace)
    test.assertNotIn("It is not built yet.", trace)
    test.assertIn("deploy.yml", bootstrap)
    test.assertNotIn("release-workflow bypass", bootstrap)


def workflows_parse_without_pyyaml(test: unittest.TestCase) -> None:
    test.assertNotIn("PyYAML", PYPROJECT.read_text(encoding="utf-8"))
    test.assertNotIn("pyyaml", PYPROJECT.read_text(encoding="utf-8").lower())
    ci_workflow_exists_and_parses(test)
    deploy_workflow_exists_and_parses(test)
    wrangler_jsonc_contract(test)
    ci_triggers_permissions_and_concurrency(test)
    deploy_triggers_permissions_and_concurrency(test)
    deploy_wrangler_guard_and_smoke(test)
    ci_python_and_design_commands(test)


publish(CicdWorkflowTests, "REQ-CICD-001", ci_workflow_exists_and_parses)
publish(CicdWorkflowTests, "REQ-CICD-001", ci_triggers_permissions_and_concurrency)
publish(CicdWorkflowTests, "REQ-CICD-001", ci_python_and_design_commands)
publish(CicdWorkflowTests, "REQ-CICD-002", deploy_workflow_exists_and_parses)
publish(CicdWorkflowTests, "REQ-CICD-002", deploy_triggers_permissions_and_concurrency)
publish(CicdWorkflowTests, "REQ-CICD-002", deploy_wrangler_guard_and_smoke)
publish(CicdWorkflowTests, "REQ-CICD-003", wrangler_jsonc_contract)
publish(CicdWorkflowTests, "REQ-CICD-004", workflows_parse_without_pyyaml)
publish(CicdWorkflowTests, "REQ-CICD-005", project_docs_record_ci_and_deploy)
