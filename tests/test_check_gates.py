from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

import check_gates as gates

SKILL_FM = """---
name: demo-skill
description: Use when demonstrating valid frontmatter for the skill pack gate checker tests.
---

# Demo
"""

DRAFT_SPEC = """---
id: demo
version: 1
status: draft
intent: intents/x.md
supersedes: null
frozen_at: null
content_hash: null
covers: []
---

# Draft
"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def spec_with_hash(covers: list[str], body: str = "# Frozen\n\nProperty: x.\n") -> str:
    covers_yaml = "\n".join(f"  - {c}" for c in covers)
    stub = f"""---
id: demo
version: 1
status: frozen
intent: intents/x.md
supersedes: null
frozen_at: 2026-12-04
content_hash: pending
covers:
{covers_yaml}
---

{body}"""
    digest = gates.hash_spec(stub)
    return stub.replace("content_hash: pending", f"content_hash: {digest}")


def test_parse_frontmatter_scalars_and_list():
    text = """---
name: foo
count: 2
covers:
  - scripts/a.py
  - src/**
flag: false
---

Body here
"""
    fields, raw, body = gates.parse_frontmatter(text)
    assert fields["name"] == "foo"
    assert fields["count"] == 2
    assert fields["covers"] == ["scripts/a.py", "src/**"]
    assert fields["flag"] is False
    assert "name: foo" in raw
    assert "Body here" in body


def test_hash_ignores_content_hash_line():
    a = spec_with_hash(["scripts/check_gates.py"])
    fields, _, _ = gates.parse_frontmatter(a)
    digest = fields["content_hash"]
    b = a.replace(digest, "0" * 64)
    assert gates.hash_spec(a) == digest
    assert gates.hash_spec(b) == digest


def test_hash_changes_when_body_changes():
    a = spec_with_hash(["scripts/x.py"], body="# A\n")
    b = spec_with_hash(["scripts/x.py"], body="# B\n")
    assert gates.hash_spec(a) != gates.hash_spec(b)


def test_check_skills_ok(tmp_path: Path):
    write(tmp_path / "skills" / "demo-skill" / "SKILL.md", SKILL_FM)
    assert gates.check_skills(tmp_path) == []


def test_check_skills_name_mismatch(tmp_path: Path):
    write(
        tmp_path / "skills" / "other" / "SKILL.md",
        SKILL_FM,
    )
    errors = gates.check_skills(tmp_path)
    assert any("does not match directory" in e for e in errors)


def test_check_skills_short_description(tmp_path: Path):
    write(
        tmp_path / "skills" / "demo-skill" / "SKILL.md",
        """---
name: demo-skill
description: too short
---

# x
""",
    )
    errors = gates.check_skills(tmp_path)
    assert any("description" in e for e in errors)


def test_check_skills_missing_frontmatter(tmp_path: Path):
    write(tmp_path / "skills" / "demo-skill" / "SKILL.md", "# no fm\n")
    errors = gates.check_skills(tmp_path)
    assert errors


def test_frozen_hash_mismatch(tmp_path: Path):
    text = spec_with_hash(["scripts/check_gates.py"])
    text = text.replace("Property: x.", "Property: mutated.")
    write(tmp_path / "specs" / "demo.v1.md", text)
    errors = gates.check_frozen_hashes(tmp_path)
    assert any("content_hash mismatch" in e for e in errors)


def test_frozen_hash_ok(tmp_path: Path):
    write(tmp_path / "specs" / "demo.v1.md", spec_with_hash(["scripts/check_gates.py"]))
    assert gates.check_frozen_hashes(tmp_path) == []


def test_draft_spec_skips_hash(tmp_path: Path):
    write(tmp_path / "specs" / "demo.v1.md", DRAFT_SPEC)
    assert gates.check_frozen_hashes(tmp_path) == []


def test_frozen_requires_covers(tmp_path: Path):
    text = spec_with_hash(["scripts/x.py"]).replace(
        "covers:\n  - scripts/x.py\n", "covers: []\n"
    )
    # hash no longer matches AND covers empty — rebuild properly
    stub = """---
id: demo
version: 1
status: frozen
intent: intents/x.md
supersedes: null
frozen_at: 2026-12-04
content_hash: pending
covers: []
---

# Frozen
"""
    digest = gates.hash_spec(stub)
    write(
        tmp_path / "specs" / "demo.v1.md",
        stub.replace("content_hash: pending", f"content_hash: {digest}"),
    )
    errors = gates.check_frozen_hashes(tmp_path)
    assert any("covers" in e for e in errors)


def test_coverage_requires_frozen_spec(tmp_path: Path):
    errors = gates.check_implementation_coverage(tmp_path, ["scripts/check_gates.py"])
    assert errors
    write(tmp_path / "specs" / "demo.v1.md", spec_with_hash(["scripts/**"]))
    errors = gates.check_implementation_coverage(tmp_path, ["scripts/check_gates.py"])
    assert errors == []


def test_coverage_unmatched_path(tmp_path: Path):
    write(tmp_path / "specs" / "demo.v1.md", spec_with_hash(["scripts/**"]))
    errors = gates.check_implementation_coverage(tmp_path, ["src/app.py"])
    assert any("src/app.py" in e for e in errors)


def test_non_implementation_changes_skip_coverage(tmp_path: Path):
    assert gates.check_implementation_coverage(tmp_path, ["README.md"]) == []


def test_append_only_allows_adds():
    rows = [("A", "intents/new.md", None), ("M", "README.md", None)]
    assert gates.check_append_only(rows) == []


def test_append_only_rejects_modify_and_delete():
    rows = [("M", "specs/demo.v1.md", None), ("D", "plans/old.md", None)]
    errors = gates.check_append_only(rows)
    assert len(errors) == 2


def test_append_only_rejects_rename():
    rows = [("R100", "intents/a.md", "intents/b.md")]
    errors = gates.check_append_only(rows)
    assert errors


def git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def test_git_name_status_and_cli(tmp_path: Path):
    git(tmp_path, "init")
    git(tmp_path, "config", "user.email", "test@example.com")
    git(tmp_path, "config", "user.name", "Test")
    write(tmp_path / "README.md", "v1\n")
    write(tmp_path / "intents" / "one.md", "hello\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "base")
    git(tmp_path, "branch", "-M", "main")
    write(tmp_path / "intents" / "two.md", "second\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "add intent")
    rows = gates.git_name_status(tmp_path, "main~1", "HEAD")
    assert ("A", "intents/two.md", None) in rows
    assert gates.check_append_only(rows) == []


def test_cli_hash(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    spec = spec_with_hash(["scripts/**"])
    path = tmp_path / "s.md"
    path.write_text(spec, encoding="utf-8")
    rc = gates.main(["hash", str(path)])
    assert rc == 0
    out = capsys.readouterr().out.strip()
    assert out == gates.parse_frontmatter(spec)[0]["content_hash"]


def test_cli_skills_failure(tmp_path: Path):
    write(tmp_path / "skills" / "x" / "SKILL.md", "# nope\n")
    rc = gates.main(["skills", "--root", str(tmp_path)])
    assert rc == 1
