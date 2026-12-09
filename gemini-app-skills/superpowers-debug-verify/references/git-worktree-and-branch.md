# Git Worktree and Branch Lifecycle via RMC

Use this guide to create isolated Git worktrees before feature work and to safely verify, integrate, and clean up a development branch on remote hosts via `@Rmc` `exec_command`. This workflow uses pure Git commands and does not depend on local CLI hooks or host-specific worktree wrappers.

## Part 1: Setting Up an Isolated Worktree

### Step 0: Detect Existing Isolation

Always check whether the target directory is already a linked worktree or a Git submodule before creating anything:

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
SUPERPROJECT=$(git rev-parse --show-superproject-working-tree 2>/dev/null || true)
BRANCH=$(git branch --show-current)
echo "GIT_DIR=$GIT_DIR GIT_COMMON=$GIT_COMMON SUPERPROJECT=$SUPERPROJECT BRANCH=$BRANCH"
```

- **If `GIT_DIR != GIT_COMMON` and `SUPERPROJECT` is empty**: You are already inside a linked worktree. Do not create a nested worktree; proceed directly to Step 2 (setup and baseline).
- **If `GIT_DIR == GIT_COMMON` (or inside a submodule)**: You are in a standard checkout. Confirm whether the user wants an isolated worktree (or honor any already-stated branch/worktree rule).

### Step 1: Select Directory, Verify Ignore Rules, and Create Worktree

Choose the worktree parent directory in this priority order:

1. Explicit user-specified path.
2. Existing `.worktrees/` directory (preferred) or `worktrees/` directory at repo root.
3. Default to `.worktrees/` at repo root.

For any project-local directory (`.worktrees` or `worktrees`), verify it is git-ignored **before** creating the worktree:

```bash
WT_DIR=".worktrees"  # or "worktrees" if that directory already exists
git check-ignore -q "${WT_DIR%/}/"
```

If it is not ignored, add it to `.gitignore` and commit that change first so worktree contents can never be committed accidentally.

Create the worktree on a new branch from the verified base ref:

```bash
git worktree add "${WT_DIR%/}/<branch-name>" -b "<branch-name>" "<base-ref>"
```

Note: On repositories following CST daily release-train routing, confirm the exact base branch per `opencode-session-ops` before branching.

### Step 2: Project Setup and Clean Baseline Verification

Run only the dependency setup needed for the repository, then run the project's test suite inside the new worktree (`cwd` set to the worktree path):

- **If baseline tests pass**: Record the baseline commit SHA and test count, and begin implementation.
- **If baseline tests fail**: Report the exact failing tests and stop to ask the user whether to investigate or proceed.

## Part 2: Finishing a Development Branch

### Step 1: Verify Tests First

Run the full project test suite on the current tree via `@Rmc` `exec_command`. If any test fails, report the failures and stop. Never offer integration options on a red suite.

### Step 2: Inspect Git State and Confirm Base Branch

Capture workspace paths and branch state before changing directories:

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
MAIN_ROOT=$(git worktree list --porcelain | awk '/^worktree /{sub(/^worktree /, ""); print; exit}')
WORKTREE_PATH=$(git rev-parse --show-toplevel)
BRANCH=$(git branch --show-current)
HEAD_SHA=$(git rev-parse HEAD)
```

Confirm the intended base branch with the user if it is not already explicit in the plan or conversation.

### Step 3: Present Integration Options

Wait for the user's integration choice unless the workflow already specified an explicit target action (for example, local commit only before review, or automated PR creation):

- **Named branch (normal checkout or worktree)**:
  1. Merge back to `<base-branch>` locally.
  2. Push and create a Pull Request.
  3. Keep the branch as-is (handle later).
- **Detached HEAD**:
  1. Push as a new branch and create a Pull Request.
  2. Keep as-is.

Do not offer "discard" unless the user explicitly asks to throw the work away.

### Step 4: Execute the Chosen Action Safely

- **Local merge**: Run from the main repo root (`MAIN_ROOT`), update `<base-branch>`, run `git merge <feature-branch>`, and re-run the full test suite on the merged result. Only if tests pass, remove a `.worktrees/` / `worktrees/` worktree and delete the merged branch (`git branch -d`).
- **Push and PR**: Push with `git push -u origin <feature-branch>` (respecting any GitHub account or quota policy on the host), create the PR against `<base-branch>`, and **keep the worktree** for PR review iterations. Never force-push a rejected branch without explicit user permission.
- **Keep as-is**: Report the branch name, 40-char `HEAD_SHA`, and worktree path.
- **Explicit discard**: Show the exact branch name, commits, and worktree path, and require the user to type the exact word `discard` before removing the worktree and running `git branch -D`.

### Step 5: Safe Worktree Cleanup

Only remove worktrees located under `.worktrees/` or `worktrees/`, and always run removal from `MAIN_ROOT`:

```bash
REAL_MAIN=$(cd "$MAIN_ROOT" && pwd -P)
REAL_WT=$(cd "$WORKTREE_PATH" && pwd -P)
if [[ -z "$REAL_MAIN" || -z "$REAL_WT" || "$REAL_WT" == "$REAL_MAIN" ]]; then
  echo "Refusing worktree removal: invalid or main repository path ($REAL_WT)" >&2
  exit 1
fi
case "$REAL_WT" in
  "$REAL_MAIN/.worktrees/"* | "$REAL_MAIN/worktrees/"*) ;;
  *)
    echo "Refusing worktree removal: path is outside .worktrees/ or worktrees/ ($REAL_WT)" >&2
    exit 1
    ;;
esac
git -C "$REAL_MAIN" worktree remove "$REAL_WT" && git -C "$REAL_MAIN" worktree prune
```

If Git refuses removal because of modified or untracked files, **never** add `--force` on your own. Run `git -C "$WORKTREE_PATH" status --porcelain -uall`, show the user the exact uncommitted files, and ask whether to commit them, move them to the main repo root, or delete them.
