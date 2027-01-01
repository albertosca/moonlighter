# CLAUDE.md

Monorepo of 5 PEP 420 namespace packages under `packages/*/moonlighter/` — never add `__init__.py` at the `moonlighter/` namespace level.

`core` (config, db, llm, plugins) · `scan` (discovery: scanners, evaluator, staleness) · `apply` (assisted composer) · `email` (reply tracking) · `full` (the MCP server: `packages/full/moonlighter/server.py` registers the tools that live in `mcp_tools/`). Entry points: `moonlighter` (MCP), `moonlighter-scan`, `moonlighter-apply`, `moonlighter-email` (JSON CLIs, one per slice).

`full` also holds the `moonlighter init` wizard (`init.py`), which writes the opencode MCP entry defined in `opencode_registration.py`.

Outside `packages/`: `guide/en|pt` (docs site source) · `scripts/` (CI checks, docs build, diagram render) · `assets/` (diagrams, social preview).

## Branches

`main` is protected: PR + 3 passing checks (`test`, `cla`, `security-audit`). A direct `git push` to main is rejected — branch, open a PR, `gh pr merge --auto --merge`.

`feat/ats-automation` holds the browser appliers deliberately removed from `main` in the assisted pivot (`37b1ac2`, 2026-08-12); that merge is not planned. Two traps: don't "restore" appliers to `main`, and don't plain-merge `main` into that branch — its tip was once an ancestor of `main`, so a fast-forward would have silently erased the code it exists to keep. A third trap: `DISCLAIMER.md` names this branch — renaming or deleting it stales that document; update both together.

## Commands

- Full suite: `uv run pytest -q` — the only green that counts; the 100% coverage gate needs the whole tree, so ANY subset run ends in `FAIL Required test coverage of 100% not reached`. That's an artifact of partial runs, not a regression: read the `N passed` line, then run the full suite before claiming green.
- `tests/performance/` compares timings within one run instead of asserting seconds (concurrent scan vs the same scan one slug at a time, ratio 0.5), and counts SQL queries for the database cases. Until 2026-11-02 it asserted absolute limits that went red at load average ~30 (green at ~5); a ratio survives load, a wall-clock limit does not. Each scanner test also asserts `errors == 0` from `stats`, because a mock the scanner never calls makes every fetch fail quickly and the timing still passes (the Ashby test mocked `post` while the scanner uses GET). If a test there still goes red, check `uptime` first, then re-run once the load drops.
- After touching the lock: `uv sync --all-packages --all-extras`, the way `ci.yml` does. A plain `uv sync` prunes the `browser` extra, and `tests/core/browser/` (`conftest.py`, `test_connect.py`, `test_close_and_detach.py`) then dies with `ModuleNotFoundError: playwright` during collection — an incomplete install, not a regression.
- e2e tests are deselected by default (`addopts` carries `-m 'not e2e and not opencode_live'`); run them with `uv run pytest -m e2e`. On `main` they need `pdflatex` and the network (live ATS form checks in `tests/application/assisted/test_live_sources.py`; browser e2e live on `feat/ats-automation`). A skipped e2e counts as a FAILURE (`tests/_e2e_guard.py`).
- opencode e2e tests need only the `opencode` CLI and talk to a local fake provider: the isolation canary `tests/core/llm/test_opencode_live.py` and `tests/test_opencode_mcp_live.py` (opencode calling moonlighter's tools). `-m opencode_live` is the one test that sends a prompt to a real provider; it needs `MOONLIGHTER_E2E_OPENCODE_MODEL`.
- Checking opencode's MCP connection: `opencode mcp list --standalone` prints "No MCP servers configured" even when a server is configured. Run `opencode mcp list --server <url>` against a running `opencode serve` instead.
- Try a tool version before merging its Dependabot PR: `uvx ruff@0.16.3 format --check packages tests`.
- Lint: `uv run ruff check .` · Format: `uv run ruff format --check .` — Ruff selects ALL (cyclomatic `C901` <= 6 included), so a `# noqa` names its code and a reason (`# noqa: CODE - reason`) and a per-file ignore in `pyproject.toml` carries a one-line reason above it.
- File length gate: `uv run python scripts/check_file_length.py` — no module over 200 lines (`limit`) and none over 250 (`ceiling`, justified or not). The only exceptions live in `[tool.moonlighter.file-length.justified]`, each with a reason; an entry for a file that is gone or back under the limit fails too. Runs in the CI `test` job right after Ruff.
- Cognitive complexity gate: `uv run complexipy packages scripts tests --max-complexity-allowed 10` from the repo root (the paths are relative to the cwd) — no function over 10. The limit lives in `[tool.complexipy]` and CI repeats it as the flag, so the two must agree. Same CI step group as the length gate.
- Types (mirror of ci.yml): `uv run mypy --package moonlighter.core --package moonlighter.discovery --package moonlighter.application --package moonlighter.tracking --package moonlighter.server --package moonlighter.app_context --package moonlighter.mcp_tools --package moonlighter.priority --package moonlighter.startup --package moonlighter.views --package moonlighter._tool_logging --package moonlighter.init --package moonlighter.opencode_registration` — always `--package`, never file paths (paths duplicate module resolution in namespace packages). `scripts/` is not a package and gets its own line, `uv run mypy scripts/` — `ci.yml` runs both. `tests/` goes through a ratchet: `uv run python scripts/check_mypy_ratchet.py` fails when a file has more errors than `scripts/mypy_tests_baseline.json` allows, and also when it has fewer — then run it with `--update` and commit the baseline. Tests need no annotations (the `tests.*` override); a new test file starts at zero errors.
- Docs site: `bash scripts/build_docs.sh` builds `guide/en` + `guide/pt` into `site/` (Zensical, one build per language, then assembled — building both into one `site_dir` wipes a language). Preview one language live: `uv run --group docs zensical serve -f zensical.en.yml`. `--stamp` is CI-only (edits the working copy, refuses a shallow clone).
- README facts: `uv run pytest -q --junitxml=test-report.xml && uv run python scripts/check_readme_facts.py --junit test-report.xml` — fails when a written number is false or stale by more than 200 tests; update the facts blocks (both READMEs, both site homes, llms.txt) and `assets/site/social-preview.svg` + its PNG together.
- Zensical is pre-1.0: build a Dependabot bump locally (`uv run --group docs --with zensical==X zensical build --strict -f zensical.en.yml`) before merging it.
- After a social-preview PNG change, re-upload it in GitHub Settings → Social preview (UI only); verify with `curl -s https://github.com/albertosca/moonlighter | grep og:image`.
- Diagrams: edit `assets/diagrams/src/*.svg` ({{fg}}/{{muted}}/{{accent}}/{{ground}}), then `uv run python scripts/render_diagrams.py` — never hand-edit the generated `*-light.svg`/`*-dark.svg`.
- CI pins uv to the version that writes the lock locally (0.14.0 since 2027-01-01) and keeps `actions/setup-python` 3.14 before `setup-uv`: the old 0.7.6 pin, alone, picked cpython-3.14.0a7 and Zensical crashed. `setup-uv` has no floating major tags since v8 — pin an exact tag.
- Zensical strips accents from heading anchors, GitHub keeps them: README links into the site are absolute site URLs, checked with their `#anchors` by `scripts/check_built_site.py`.
- `.gitignore` anchors `/site/` on purpose — unanchored `site/` also ignores `assets/site/`.
- Public copy (READMEs, guide/, plugin and package descriptions): banned claims and the approved headline live in `docs/superpowers/product-marketing.md` — read it first.

## Quick DB access

Read with `sqlite3 "file:$HOME/.moonlighter/moonlighter.db?mode=ro" "SELECT ..."` (the DB under `MOONLIGHTER_HOME`, default `~/.moonlighter`).

`init_db()` runs every pending migration on the database it opens. Called from a checkout on a branch with a new migration, it migrates the live DB to a schema `main` has never seen (2026-11-17: a one-liner here moved it from v6 to v10 mid-branch). Use the peewee models (`uv run python -c "from moonlighter.core.db import init_db, Job; init_db(); ..."`) only from `main`.

Peewee's `.id` and `.get_or_create` are declared once on `BaseModel` in `core/db.py`. `get_or_create` is peewee `Model`'s own classmethod (the stubs declare it untyped); `.id` is synthesized by its metaclass, and `.DoesNotExist` comes typed from the stubs since peewee 4.5.5. peewee has vendored stubs since 4.1.1 (the lock has 4.5.3), so mypy sees a real class and these stopped being implicit — fix at that shared base, never with per-call-site `type: ignore`.

## Docs

`docs/superpowers/` is a **symlink** to `~/Programming/private-project-docs/moonlighter` (a separate private repo). Git run from inside moonlighter sees nothing there: it answers `beyond a symbolic link` and exits non-zero, which reads as "untracked" — and leads to the wrong conclusion that specs, plans and dossiers can't be recovered. They can. Commit those changes from inside `~/Programming/private-project-docs`.

## Releases

Versions move in lockstep BY HAND: bump all five `pyproject.toml`, the four `==` pins in `moonlighter-full` AND `.claude-plugin/plugin.json` together (Claude Code keys plugin updates by that version; it sat at 0.1.0 through 0.1.11). `scripts/check_version_lockstep.py` runs as the CI `test` job's first step and fails fast (before installing anything) if any of them drift from `moonlighter-full`.

Publish: an annotated tag `vX.Y.Z` on the merge commit triggers `publish.yml` (verify, then one PyPI job per package); `build` is skipped on a tag run, which is expected.

For about a minute after the publish jobs go green, `uvx --from moonlighter==X.Y.Z` can answer "no version" while the PyPI JSON API already lists it. That is index propagation: retry before calling the release broken.
