# Worktree

```bash
# Green baseline
git switch <baseline_ref>
# run the repo test command; must be green

git worktree add -b impl/<plan-id>/<task-id> /tmp/wt-<task-id> <baseline_ref>
cd /tmp/wt-<task-id>

# ... TDD ...

git add -A
git commit -m "test: <task-id> failing case"
# then after green:
git commit -m "feat: <task-id> <behavior>"

# later
git worktree remove /tmp/wt-<task-id>
```
