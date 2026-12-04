#!/usr/bin/env python3
"""Merge gates for spec-driven development.

Checks:
  - skills/*/SKILL.md YAML frontmatter (name, description)
  - frozen spec content_hash matches canonical bytes
  - gated paths are covered by a frozen spec that already exists on the base
  - intents/specs/plans/audits are append-only versus a git base
  - CI still runs the checker with full history
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

ARTIFACT_DIRS = ("intents", "specs", "plans", "audits")
# Gated paths require a frozen covering spec. Everything else is exempt
# (README, DESIGN, LICENSE, CONSTITUTION, AGENTS, examples, tests, etc.).
GATED_PREFIXES = ("scripts/", "src/", "skills/", ".github/workflows/")
GATED_FILES = ("pyproject.toml",)
IMPLEMENTATION_PREFIXES = GATED_PREFIXES  # backward-compatible alias
MIN_DESCRIPTION_LEN = 40
CI_WORKFLOW_REL = ".github/workflows/ci.yml"


class GateError(Exception):
    pass


def parse_frontmatter(text: str) -> tuple[dict, str, str]:
    """Return (fields, frontmatter_raw, body)."""
    if not text.startswith("---"):
        raise GateError("missing YAML frontmatter delimited by ---")
    rest = text[3:]
    if rest.startswith("\r\n"):
        rest = rest[2:]
    elif rest.startswith("\n"):
        rest = rest[1:]
    else:
        raise GateError("missing YAML frontmatter delimited by ---")

    closer = "\n---"
    idx = rest.find(closer)
    if idx < 0:
        raise GateError("unterminated YAML frontmatter")
    raw = rest[:idx]
    after = rest[idx + len(closer) :]
    if after.startswith("\r\n"):
        body = after[2:]
    elif after.startswith("\n"):
        body = after[1:]
    else:
        body = after
    fields = parse_simple_yaml(raw)
    return fields, raw, body


def parse_simple_yaml(raw: str) -> dict:
    """Minimal YAML subset: keys, scalars, and dash lists."""
    fields: dict = {}
    lines = raw.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.strip().startswith("#"):
            i += 1
            continue
        if line.startswith(" ") or line.startswith("\t"):
            raise GateError(f"unexpected indent in frontmatter: {line!r}")
        if ":" not in line:
            raise GateError(f"expected key: value in frontmatter: {line!r}")
        key, _, remainder = line.partition(":")
        key = key.strip()
        remainder = remainder.strip()
        if remainder == "":
            items: list[str] = []
            i += 1
            while i < len(lines) and (
                lines[i].startswith("  - ") or lines[i].startswith("\t- ")
            ):
                item = lines[i].lstrip()[2:].strip()
                items.append(_scalar(item))
                i += 1
            fields[key] = items
            continue
        fields[key] = _scalar(remainder)
        i += 1
    return fields


def _scalar(value: str):
    if value in ("null", "~", ""):
        return None
    if value in ("true", "True"):
        return True
    if value in ("false", "False"):
        return False
    if (value.startswith('"') and value.endswith('"')) or (
        value.startswith("'") and value.endswith("'")
    ):
        return value[1:-1]
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [_scalar(part.strip()) for part in inner.split(",")]
    if re.fullmatch(r"-?\d+", value) and len(value.lstrip("-")) < 16:
        return int(value)
    return value


def normalize_newlines(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def drop_content_hash_line(frontmatter_raw: str) -> str:
    kept = [
        line
        for line in normalize_newlines(frontmatter_raw).split("\n")
        if not line.startswith("content_hash:")
    ]
    return "\n".join(kept)


def canonical_spec_bytes(text: str) -> bytes:
    text = normalize_newlines(text)
    _, raw, body = parse_frontmatter(text)
    canonical_fm = drop_content_hash_line(raw)
    payload = f"{canonical_fm}\n---\n{body}"
    if not payload.endswith("\n"):
        payload += "\n"
    return payload.encode("utf-8")


def hash_spec(text: str) -> str:
    return hashlib.sha256(canonical_spec_bytes(text)).hexdigest()


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def iter_skill_files(root: Path) -> list[Path]:
    skills = root / "skills"
    if not skills.is_dir():
        return []
    return sorted(skills.glob("*/SKILL.md"))


def check_skills(root: Path) -> list[str]:
    errors: list[str] = []
    files = iter_skill_files(root)
    if not files:
        errors.append("no skills/*/SKILL.md files found")
        return errors
    for path in files:
        rel = path.relative_to(root).as_posix()
        dirname = path.parent.name
        try:
            fields, _, _ = parse_frontmatter(path.read_text(encoding="utf-8"))
        except GateError as exc:
            errors.append(f"{rel}: {exc}")
            continue
        name = fields.get("name")
        description = fields.get("description")
        if not name:
            errors.append(f"{rel}: missing frontmatter field 'name'")
        elif name != dirname:
            errors.append(
                f"{rel}: name {name!r} does not match directory {dirname!r}"
            )
        if not description or not isinstance(description, str):
            errors.append(f"{rel}: missing frontmatter field 'description'")
        elif len(description.strip()) < MIN_DESCRIPTION_LEN:
            errors.append(
                f"{rel}: description must say when to use the skill "
                f"({MIN_DESCRIPTION_LEN}+ characters)"
            )
    return errors


def iter_spec_files(root: Path) -> list[Path]:
    specs = root / "specs"
    if not specs.is_dir():
        return []
    return sorted(p for p in specs.rglob("*.md") if p.name != "README.md")


def check_frozen_hashes(root: Path) -> list[str]:
    errors: list[str] = []
    for path in iter_spec_files(root):
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        try:
            fields, _, _ = parse_frontmatter(text)
        except GateError as exc:
            errors.append(f"{rel}: {exc}")
            continue
        status = fields.get("status")
        if status != "frozen":
            continue
        expected = fields.get("content_hash")
        if not expected or not isinstance(expected, str):
            errors.append(f"{rel}: frozen spec missing content_hash")
            continue
        actual = hash_spec(text)
        if actual != expected:
            errors.append(
                f"{rel}: content_hash mismatch (expected {expected}, got {actual})"
            )
        covers = fields.get("covers")
        if covers is None or covers == []:
            errors.append(
                f"{rel}: frozen spec must declare covers: globs for implementation paths"
            )
    return errors


def frozen_specs(root: Path) -> list[tuple[Path, dict]]:
    out: list[tuple[Path, dict]] = []
    for path in iter_spec_files(root):
        text = path.read_text(encoding="utf-8")
        try:
            fields, _, _ = parse_frontmatter(text)
        except GateError:
            continue
        if fields.get("status") == "frozen":
            out.append((path, fields))
    return out


def is_implementation_path(path: str) -> bool:
    posix = path.replace("\\", "/")
    if posix in GATED_FILES:
        return True
    return posix.startswith(GATED_PREFIXES)


def path_matches_glob(path: str, pattern: str) -> bool:
    from fnmatch import fnmatch

    posix = path.replace("\\", "/")
    pat = pattern.replace("\\", "/")
    if fnmatch(posix, pat):
        return True
    if not pat.startswith("**/") and fnmatch(posix, "**/" + pat):
        return True
    return False


def check_implementation_coverage(
    root: Path, changed_files: list[str]
) -> list[str]:
    impl = [f for f in changed_files if is_implementation_path(f)]
    if not impl:
        return []
    frozen = frozen_specs(root)
    if not frozen:
        return [
            "implementation files changed but no frozen spec exists: "
            + ", ".join(impl)
        ]
    errors: list[str] = []
    for path in impl:
        covering = []
        for spec_path, fields in frozen:
            covers = fields.get("covers") or []
            if isinstance(covers, str):
                covers = [covers]
            if any(path_matches_glob(path, glob) for glob in covers):
                covering.append(spec_path)
        if not covering:
            errors.append(
                f"{path}: no frozen spec covers this implementation path"
            )
    return errors


def is_artifact_path(path: str) -> bool:
    posix = path.replace("\\", "/")
    return any(
        posix == d or posix.startswith(d + "/") for d in ARTIFACT_DIRS
    )


def check_append_only(name_status: list[tuple[str, str, str | None]]) -> list[str]:
    """name_status: list of (status, path, new_path_if_rename)."""
    errors: list[str] = []
    for status, path, new_path in name_status:
        candidates = [path]
        if new_path:
            candidates.append(new_path)
        if not any(is_artifact_path(p) for p in candidates):
            continue
        if status.startswith("A"):
            continue
        errors.append(
            f"append-only violation: {status} {path}"
            + (f" -> {new_path}" if new_path else "")
            + " (intents/specs/plans/audits may only be added)"
        )
    return errors


def git_name_status(root: Path, base: str, head: str) -> list[tuple[str, str, str | None]]:
    result = subprocess.run(
        ["git", "diff", "--name-status", f"{base}...{head}"],
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise GateError(result.stderr.strip() or "git diff failed")
    rows: list[tuple[str, str, str | None]] = []
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        status = parts[0]
        if status.startswith("R") or status.startswith("C"):
            rows.append((status, parts[1], parts[2]))
        else:
            rows.append((status, parts[1], None))
    return rows


def _rev_parse(root: Path, rev: str) -> str | None:
    result = subprocess.run(
        ["git", "rev-parse", "--verify", rev],
        cwd=root,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def _is_zero_sha(value: str) -> bool:
    return bool(value) and set(value) <= {"0"}


def detect_base(root: Path) -> str | None:
    explicit = os.environ.get("GATES_BASE")
    if explicit:
        return explicit
    base_ref = os.environ.get("GITHUB_BASE_REF")
    if base_ref:
        return f"origin/{base_ref}"
    before = os.environ.get("GATES_PUSH_BEFORE", "")
    if before and not _is_zero_sha(before) and _rev_parse(root, before):
        return before
    origin = _rev_parse(root, "origin/main")
    head = _rev_parse(root, "HEAD")
    if origin and head and origin != head:
        return "origin/main"
    parent = _rev_parse(root, "HEAD~1")
    if parent:
        return "HEAD~1"
    return None


def git_show(root: Path, rev: str, path: str) -> str | None:
    result = subprocess.run(
        ["git", "show", f"{rev}:{path}"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout


def spec_frozen_at(root: Path, spec_rel: str, rev: str) -> bool:
    text = git_show(root, rev, spec_rel)
    if text is None:
        return False
    try:
        fields, _, _ = parse_frontmatter(text)
    except GateError:
        return False
    return fields.get("status") == "frozen"


def covering_specs(root: Path, path: str) -> list[Path]:
    covering: list[Path] = []
    for spec_path, fields in frozen_specs(root):
        covers = fields.get("covers") or []
        if isinstance(covers, str):
            covers = [covers]
        if any(path_matches_glob(path, glob) for glob in covers):
            covering.append(spec_path)
    return covering


def check_spec_frozen_on_base(
    root: Path, changed_files: list[str], base: str
) -> list[str]:
    errors: list[str] = []
    for path in changed_files:
        if not is_implementation_path(path):
            continue
        covering = covering_specs(root, path)
        if not covering:
            continue
        if any(
            spec_frozen_at(root, spec.relative_to(root).as_posix(), base)
            for spec in covering
        ):
            continue
        errors.append(
            f"{path}: covering spec must already be frozen on base {base} "
            "(a spec may not land in the same change as the code it covers)"
        )
    return errors


def check_workflow_integrity(
    root: Path, changed_files: list[str] | None = None
) -> list[str]:
    changed = [f.replace("\\", "/") for f in (changed_files or [])]
    workflow_touched = any(f.startswith(".github/workflows/") for f in changed)
    path = root / CI_WORKFLOW_REL
    if not path.is_file():
        if workflow_touched:
            return [
                f"{CI_WORKFLOW_REL}: merge-gate workflow is missing; "
                "removing it is a gate failure"
            ]
        return []
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    if "check_gates.py" not in text:
        errors.append(
            f"{CI_WORKFLOW_REL}: must invoke scripts/check_gates.py"
        )
    if not re.search(r"fetch-depth:\s*['\"]?0['\"]?", text):
        errors.append(
            f"{CI_WORKFLOW_REL}: must checkout with fetch-depth: 0"
        )
    if "pytest" not in text:
        errors.append(f"{CI_WORKFLOW_REL}: must run pytest")
    return errors


def in_github_actions() -> bool:
    return os.environ.get("GITHUB_ACTIONS") == "true"


def missing_base_error() -> str:
    return (
        "no resolvable git base for append-only/coverage gates; "
        "set --base / GATES_BASE, or pass --allow-missing-base for local runs "
        "(opt-out is ignored in GitHub Actions)"
    )


def run_all(root: Path, *, allow_missing_base: bool = False) -> list[str]:
    errors: list[str] = []
    errors.extend(check_skills(root))
    errors.extend(check_frozen_hashes(root))
    if in_github_actions():
        allow_missing_base = False
    base = detect_base(root)
    rows: list[tuple[str, str, str | None]] = []
    changed: list[str] = []
    if not base:
        if not allow_missing_base:
            errors.append(missing_base_error())
    else:
        try:
            rows = git_name_status(root, base, "HEAD")
        except GateError as exc:
            errors.append(str(exc) or "git diff failed against base")
            rows = []
        errors.extend(check_append_only(rows))
        for _status, path, new_path in rows:
            changed.append(new_path or path)
        errors.extend(check_implementation_coverage(root, changed))
        errors.extend(check_spec_frozen_on_base(root, changed, base))
    errors.extend(check_workflow_integrity(root, changed))
    return errors


def cmd_hash(path: Path) -> int:
    text = path.read_text(encoding="utf-8")
    print(hash_spec(text))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Spec-driven merge gates")
    parser.add_argument(
        "command",
        nargs="?",
        default="all",
        choices=["all", "skills", "frozen-hashes", "append-only", "coverage", "hash"],
    )
    parser.add_argument("path", nargs="?", help="spec file for hash")
    parser.add_argument("--root", type=Path, default=None)
    parser.add_argument("--base", default=None)
    parser.add_argument(
        "--changed",
        nargs="*",
        default=None,
        help="explicit changed files for coverage (tests)",
    )
    parser.add_argument(
        "--allow-missing-base",
        action="store_true",
        help="local only: skip diff gates when no git base can be resolved",
    )
    args = parser.parse_args(argv)
    root = (args.root or repo_root()).resolve()
    if args.base:
        os.environ["GATES_BASE"] = args.base
    if args.allow_missing_base:
        os.environ["GATES_ALLOW_MISSING_BASE"] = "1"

    try:
        if args.command == "hash":
            if not args.path:
                print("hash requires a spec path", file=sys.stderr)
                return 2
            return cmd_hash(Path(args.path))
        if args.command == "skills":
            errors = check_skills(root)
        elif args.command == "frozen-hashes":
            errors = check_frozen_hashes(root)
        elif args.command == "append-only":
            base = detect_base(root)
            if not base:
                if args.allow_missing_base and not in_github_actions():
                    print("no git base; skipping append-only")
                    return 0
                print(missing_base_error(), file=sys.stderr)
                return 1
            errors = check_append_only(git_name_status(root, base, "HEAD"))
        elif args.command == "coverage":
            if args.changed is not None:
                errors = check_implementation_coverage(root, args.changed)
            else:
                base = detect_base(root)
                if not base:
                    if args.allow_missing_base and not in_github_actions():
                        print("no git base; skipping coverage")
                        return 0
                    print(missing_base_error(), file=sys.stderr)
                    return 1
                rows = git_name_status(root, base, "HEAD")
                changed = [new or path for _, path, new in rows]
                errors = check_implementation_coverage(root, changed)
                errors.extend(check_spec_frozen_on_base(root, changed, base))
        else:
            errors = run_all(root, allow_missing_base=args.allow_missing_base)
    except GateError as exc:
        print(exc, file=sys.stderr)
        return 1

    if errors:
        print("gate failures:")
        for err in errors:
            print(f"  - {err}")
        return 1
    print("gates passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
