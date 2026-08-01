from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / "skills"
REQUIRED_HEADINGS = (
    "## Activation notice",
    "## Workflow",
    "## Output contract",
    "## Verified examples",
    "## Gotchas",
)
MARKDOWN_LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
DESCRIPTION_EXCLUSION_MARKERS = (
    "不要",
    "不用于",
    "不触发",
    "不适用",
    "不应触发",
    "无需触发",
    "Do not use",
    "should not trigger",
)
ACTIVATION_NOTICE_PATTERNS = (
    re.compile(r"^> 🧩 已启用 Skill：`([^`]+)` — .+。$", flags=re.MULTILINE),
    re.compile(r"^`\[Skill: ([a-z0-9-]+)\] .+。`$", flags=re.MULTILINE),
)
MIN_TRIGGER_CLASS_RATIO = 0.20


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter")
    try:
        raw, body = text[4:].split("\n---\n", 1)
    except ValueError as exc:
        raise ValueError("frontmatter must end with ---") from exc

    fields: dict[str, str] = {}
    for line in raw.splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"([a-z][a-z0-9-]*):\s*(.+)", line)
        if not match:
            raise ValueError(f"unsupported frontmatter line: {line!r}")
        fields[match.group(1)] = match.group(2).strip()
    return fields, body


def validate_skill(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    skill_file = skill_dir / "SKILL.md"
    examples_file = skill_dir / "references" / "examples.md"
    evals_file = skill_dir / "references" / "trigger-evals.json"
    openai_file = skill_dir / "agents" / "openai.yaml"

    for required in (skill_file, examples_file, evals_file, openai_file):
        if not required.is_file():
            errors.append(f"missing required file: {required.relative_to(ROOT)}")
    if errors:
        return errors

    text = skill_file.read_text(encoding="utf-8")
    if "TODO" in text or "[PLACEHOLDER]" in text:
        errors.append("SKILL.md contains TODO or placeholder text")

    try:
        fields, body = parse_frontmatter(text)
    except ValueError as exc:
        errors.append(str(exc))
        return errors

    if set(fields) != {"name", "description"}:
        errors.append("frontmatter must contain only name and description")
    if fields.get("name") != skill_dir.name:
        errors.append("frontmatter name must match the skill folder")

    description = fields.get("description", "")
    if not 50 <= len(description) <= 500:
        errors.append(
            f"description length must be 50-500 characters; got {len(description)}"
        )
    if not any(marker in description for marker in DESCRIPTION_EXCLUSION_MARKERS):
        errors.append("description must state at least one exclusion boundary")
    if description.count("；") > 8 or description.count(";") > 8:
        errors.append("description appears to be a keyword or trigger list")
    if "只要用户" in description:
        errors.append("description contains an over-broad '只要用户' trigger")

    if len(body.splitlines()) > 200:
        errors.append("SKILL.md body must not exceed 200 lines")
    if len(body) > 12_000:
        errors.append("SKILL.md body must not exceed 12,000 characters")
    for heading in REQUIRED_HEADINGS:
        if heading not in body:
            errors.append(f"missing heading: {heading}")
    activation_notice = next(
        (
            match
            for pattern in ACTIVATION_NOTICE_PATTERNS
            if (match := pattern.search(body)) is not None
        ),
        None,
    )
    if activation_notice is None:
        errors.append(
            "activation notice must use a supported exact first-line form containing "
            "the skill name"
        )
    elif activation_notice.group(1) != skill_dir.name:
        errors.append("activation notice skill name must match the skill folder")
    if "面向用户的回复必须以这一行开头，包括隐式触发" not in body:
        errors.append(
            "activation notice must be required as the first user-facing line, "
            "including implicit activation"
        )
    for marker in ("### Should trigger", "### Should not trigger"):
        if marker not in body:
            errors.append(f"missing verified example marker: {marker}")

    examples = examples_file.read_text(encoding="utf-8")
    if len(re.findall(r"^## Example\b", examples, flags=re.MULTILINE)) < 2:
        errors.append("references/examples.md must contain at least two ## Example entries")
    for marker in ("**Input", "**Expected"):
        if marker not in examples:
            errors.append(f"references/examples.md is missing {marker} sections")

    linked_files: set[Path] = set()
    for source_file in (skill_file, examples_file):
        source_text = source_file.read_text(encoding="utf-8")
        for raw_target in MARKDOWN_LINK.findall(source_text):
            if raw_target.startswith(("http://", "https://", "#")):
                continue
            target = (source_file.parent / raw_target).resolve()
            if skill_dir.resolve() not in target.parents and target != skill_dir.resolve():
                errors.append(
                    f"local link escapes skill directory: {source_file.name} -> {raw_target}"
                )
                continue
            if not target.exists():
                errors.append(
                    f"broken local link: {source_file.relative_to(skill_dir)} -> {raw_target}"
                )
            elif target.is_file():
                linked_files.add(target)

    for reference_file in (skill_dir / "references").rglob("*"):
        if reference_file.is_file() and reference_file.resolve() not in linked_files:
            errors.append(
                f"orphan reference not linked from SKILL.md/examples.md: "
                f"{reference_file.relative_to(skill_dir)}"
            )

    openai_text = openai_file.read_text(encoding="utf-8")
    if f"${skill_dir.name}" not in openai_text:
        errors.append("agents/openai.yaml default_prompt must mention the skill as $name")

    try:
        evals = json.loads(evals_file.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        errors.append(f"invalid trigger eval JSON: {exc}")
        return errors

    if not isinstance(evals, list) or len(evals) < 20:
        errors.append("trigger-evals.json must be a list with at least 20 items")
        return errors

    valid_items = [
        item
        for item in evals
        if isinstance(item, dict)
        and isinstance(item.get("query"), str)
        and isinstance(item.get("should_trigger"), bool)
        and isinstance(item.get("rationale"), str)
    ]
    if len(valid_items) != len(evals):
        errors.append(
            "each trigger eval needs query, boolean should_trigger, and rationale"
        )
        return errors

    queries = [item["query"].strip() for item in evals]
    if len(set(queries)) != len(queries):
        errors.append("trigger eval queries must be unique")
    if any(len(query) < 12 for query in queries):
        errors.append("trigger eval queries must be realistic, not short keyword probes")

    positive_count = sum(item["should_trigger"] for item in evals)
    negative_count = len(evals) - positive_count
    minimum_class_count = math.ceil(len(evals) * MIN_TRIGGER_CLASS_RATIO)
    if positive_count < minimum_class_count or negative_count < minimum_class_count:
        errors.append(
            "positive and negative trigger evals must each represent at least 20% "
            "of the development set"
        )
    for item in evals:
        if not item["should_trigger"] and item.get("near_miss") is not True:
            errors.append(
                f"negative eval must set near_miss=true: {item['query'][:60]}"
            )

    return errors


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (AttributeError, OSError):
            pass

    if not SKILLS_DIR.is_dir():
        print(f"ERROR: missing {SKILLS_DIR}")
        return 1

    skill_dirs = sorted(path for path in SKILLS_DIR.iterdir() if path.is_dir())
    if not skill_dirs:
        print("ERROR: no skill directories found")
        return 1

    failed = False
    for skill_dir in skill_dirs:
        errors = validate_skill(skill_dir)
        if errors:
            failed = True
            print(f"[FAIL] {skill_dir.name}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"[PASS] {skill_dir.name}")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
