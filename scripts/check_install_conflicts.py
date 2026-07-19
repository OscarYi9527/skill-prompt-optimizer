from __future__ import annotations

import hashlib
import sys
from pathlib import Path


HOME = Path.home()
LEGACY_PATHS = (
    HOME / ".agents" / "skills" / "prompt-optimizer",
    HOME / ".codex" / "skills" / "prompt-optimizer",
)
NEW_SKILL_NAMES = (
    "request-refiner",
    "ai-answer-critic",
    "debug-diagnosis-reset",
)
SEARCH_ROOTS = (
    HOME / ".agents" / "skills",
    HOME / ".codex" / "skills",
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def main() -> int:
    conflicts: list[str] = []
    for path in LEGACY_PATHS:
        skill_file = path / "SKILL.md"
        if skill_file.is_file():
            conflicts.append(
                f"legacy prompt-optimizer is still installed: {path} "
                f"(SKILL.md sha256={digest(skill_file)})"
            )

    for skill_name in NEW_SKILL_NAMES:
        installations = []
        for root in SEARCH_ROOTS:
            skill_file = root / skill_name / "SKILL.md"
            if skill_file.is_file():
                installations.append(skill_file)
        if len(installations) > 1:
            hashes = ", ".join(f"{path}={digest(path)}" for path in installations)
            conflicts.append(f"duplicate installations for {skill_name}: {hashes}")

    if conflicts:
        print("[CONFLICT]")
        for conflict in conflicts:
            print(f"  - {conflict}")
        print("Remove or archive obsolete copies before production trigger testing.")
        return 1

    print("[PASS] no legacy or duplicate skill installations found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
