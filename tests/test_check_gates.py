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


INTACT_WORKFLOW = """name: ci
on: [push]
jobs:
  gates:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - run: python -m pytest
      - run: python scripts/check_gates.py
"""


@pytest.fixture
def isolated_gate_env(monkeypatch: pytest.MonkeyPatch):
    for key in (
        "GATES_BASE",
        "GATES_PUSH_BEFORE",
        "GATES_ALLOW_MISSING_BASE",
        "GITHUB_BASE_REF",
        "GITHUB_EVENT_NAME",
        "GITHUB_ACTIONS",
    ):
        monkeypatch.delenv(key, raising=False)
    yield monkeypatch


def _git_repo(tmp_path: Path) -> Path:
    git(tmp_path, "init")
    git(tmp_path, "config", "user.email", "test@example.com")
    git(tmp_path, "config", "user.name", "Test")
    git(tmp_path, "config", "commit.gpgsign", "false")
    return tmp_path


def test_scalar_keeps_all_digit_hash_as_string():
    digest = "1" * 64
    fields, _, _ = gates.parse_frontmatter(
        f"""---
id: demo
content_hash: {digest}
count: 2
---

body
"""
    )
    assert fields["content_hash"] == digest
    assert isinstance(fields["content_hash"], str)
    assert fields["count"] == 2


def test_detect_base_pr_uses_origin_base_ref(tmp_path: Path, isolated_gate_env):
    _git_repo(tmp_path)
    write(tmp_path / "README.md", "a\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "init")
    git(tmp_path, "branch", "-M", "main")
    git(tmp_path, "checkout", "-b", "feature")
    write(tmp_path / "README.md", "b\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "feat")
    git(tmp_path, "remote", "add", "origin", str(tmp_path))
    git(tmp_path, "update-ref", "refs/remotes/origin/main", "main")
    isolated_gate_env.setenv("GITHUB_BASE_REF", "main")
    assert gates.detect_base(tmp_path) == "origin/main"


def test_detect_base_push_uses_before_sha(tmp_path: Path, isolated_gate_env):
    _git_repo(tmp_path)
    write(tmp_path / "README.md", "a\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "init")
    git(tmp_path, "branch", "-M", "main")
    before = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=tmp_path, text=True
    ).strip()
    write(tmp_path / "README.md", "b\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "push")
    git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    isolated_gate_env.setenv("GATES_PUSH_BEFORE", before)
    isolated_gate_env.setenv("GITHUB_EVENT_NAME", "push")
    assert gates.detect_base(tmp_path) == before


def test_detect_base_when_origin_main_equals_head_uses_parent(
    tmp_path: Path, isolated_gate_env
):
    _git_repo(tmp_path)
    write(tmp_path / "README.md", "a\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "init")
    git(tmp_path, "branch", "-M", "main")
    write(tmp_path / "README.md", "b\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "tip")
    git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    parent = subprocess.check_output(
        ["git", "rev-parse", "HEAD~1"], cwd=tmp_path, text=True
    ).strip()
    assert gates.detect_base(tmp_path) in {"HEAD~1", parent}


def test_detect_base_missing_returns_none(tmp_path: Path, isolated_gate_env):
    # Not a git repo and no env: cannot resolve a base.
    assert gates.detect_base(tmp_path) is None


def test_run_all_missing_base_fail_closed(
    tmp_path: Path, isolated_gate_env, capsys: pytest.CaptureFixture[str]
):
    write(tmp_path / "skills" / "demo-skill" / "SKILL.md", SKILL_FM)
    rc = gates.main(["all", "--root", str(tmp_path)])
    captured = capsys.readouterr()
    assert rc == 1
    assert "gates passed" not in captured.out
    assert "base" in (captured.out + captured.err).lower()


def test_run_all_missing_base_opt_out_local(
    tmp_path: Path, isolated_gate_env, capsys: pytest.CaptureFixture[str]
):
    write(tmp_path / "skills" / "demo-skill" / "SKILL.md", SKILL_FM)
    rc = gates.main(["all", "--root", str(tmp_path), "--allow-missing-base"])
    captured = capsys.readouterr()
    assert rc == 0
    assert "gates passed" in captured.out


def test_coverage_workflows_skills_and_pyproject_require_spec(tmp_path: Path):
    write(tmp_path / "specs" / "demo.v1.md", spec_with_hash(["scripts/**"]))
    for path in (
        ".github/workflows/ci.yml",
        "skills/ai-native-bootstrap/SKILL.md",
        "pyproject.toml",
    ):
        errors = gates.check_implementation_coverage(tmp_path, [path])
        assert any(path in e for e in errors), path


def test_coverage_docs_are_exempt(tmp_path: Path):
    assert gates.check_implementation_coverage(tmp_path, ["README.md"]) == []
    assert gates.check_implementation_coverage(tmp_path, ["DESIGN.md"]) == []
    assert gates.check_implementation_coverage(tmp_path, ["tests/test_check_gates.py"]) == []


def test_spec_same_change_as_code_fails(tmp_path: Path):
    _git_repo(tmp_path)
    write(tmp_path / "README.md", "base\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "base")
    write(tmp_path / "scripts" / "check_gates.py", "print(1)\n")
    write(tmp_path / "specs" / "demo.v1.md", spec_with_hash(["scripts/**"]))
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "spec+code")
    errors = gates.check_spec_frozen_on_base(
        tmp_path, ["scripts/check_gates.py"], "HEAD~1"
    )
    assert errors


def test_spec_frozen_on_base_passes(tmp_path: Path):
    _git_repo(tmp_path)
    write(tmp_path / "README.md", "base\n")
    write(tmp_path / "specs" / "demo.v1.md", spec_with_hash(["scripts/**"]))
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "spec first")
    write(tmp_path / "scripts" / "check_gates.py", "print(1)\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "code later")
    errors = gates.check_spec_frozen_on_base(
        tmp_path, ["scripts/check_gates.py"], "HEAD~1"
    )
    assert errors == []


def test_workflow_missing_gate_step_fails(tmp_path: Path):
    write(
        tmp_path / ".github" / "workflows" / "ci.yml",
        "name: ci\non: [push]\njobs: {}\n",
    )
    errors = gates.check_workflow_integrity(tmp_path, [".github/workflows/ci.yml"])
    assert errors


def test_workflow_intact_passes(tmp_path: Path):
    write(tmp_path / ".github" / "workflows" / "ci.yml", INTACT_WORKFLOW)
    assert (
        gates.check_workflow_integrity(tmp_path, [".github/workflows/ci.yml"]) == []
    )


def test_template_check_gates_matches_canonical():
    root = Path(__file__).resolve().parent.parent
    canonical = (root / "scripts" / "check_gates.py").read_bytes()
    template = (
        root / "skills" / "ai-native-bootstrap" / "templates" / "ci" / "check_gates.py"
    ).read_bytes()
    assert template == canonical
