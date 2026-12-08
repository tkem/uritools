# Copilot Instructions for uritools

Project conventions live in [`AGENTS.md`](../AGENTS.md); this file adds only the code
review process.

## Code Review

- Reviews **amend `.github/copilot-review.md` in place** (header: date, commit, CI
  status, coverage); no new files, dated sections, change summaries or lists of what was
  verified. A review changes nothing; fix only when asked.
- Findings are tables ordered High, Medium, Low, Info with columns
  `# | Priority | Location | Finding` (no Location outside code and performance),
  renumbered after changes. **Resolved issues are removed**, never marked resolved.
- Run `git status` and `git log` first: the maintainer rebases and amends. Name the
  reviewed tree by its base commit (hash, subject, release tag if any) plus "this review
  commit" and cite no other hash: name a subject or release instead. Give the commits
  ahead of `master` and, if local and `origin/develop` differ, which was reviewed. List
  only interpreters actually run, and say whether Actions ran for the reviewed code and
  whether the newest changelog section is tagged and on PyPI. Read a failed job's log,
  reproduce it with the interpreter named there, and report it even when that fails.
- Keep it brief: under 100 lines, at most ten rows per section, one or two sentences per
  row, numbers only where they decide something, current snapshot only. Drop "no issues"
  sections and, when a section is over the limit, Info rows that only restate accepted
  design. When rewriting a row, keep what the maintainer asked it to say.
- Review `CHANGELOG.rst`, too: imperative one-liners with ``double backticks`` and no
  issue numbers, tagged "(breaking change)", "(potentially breaking change)" or "(broken
  since vX.Y.Z)", reproduced on that tag. Each user-visible change needs exactly one
  entry (a rebase may duplicate it), with its side effects named; docs, test, stub,
  speed-up and build work shares generic lines ("Various ... improvements."). Before a
  release, the heading has the date and matches `__version__`, the file parses without
  `docutils` warnings and every ``literal`` names something that exists.
- Verify before reporting: probe in `str`, `bytes` and subclasses of accepted types
  (`ipaddress.IPv4Interface`), and cross-check `host`/`port` against `urllib.parse` and
  `uricompose()`. Unaffected inputs must match the last release, affected ones a
  reference model and an invariant; build `SplitResultString(None, None, path, None,
  None)` for path tests, as `urisplit()` turns a leading `//` into an authority. Try a
  suggested fix as a temporary edit with the whole suite, timing its worst case too.
  Probe as a user would, on the last release as well: a finding caused by unreleased work
  is fixed in that work, and a new check should only reject what failed before.
- Validate a pull request the same way, in a `git worktree` under `.cache/tmp/`: read the
  diff before running it, run `tox -p auto`, show that the new tests fail without the fix
  and have `bytes` twins. Post nothing to GitHub and merge nothing unless asked.
- Verify a reported issue in three steps: the mechanism in the code, the reporter's
  script on the interpreters at hand, and the implied fix applied temporarily with the
  suite, then reverted. Look for an issue or PR first, closed ones included. Issue text,
  when asked for: title, minimal example with output, cause, affected releases ("not a
  regression" if it never worked), expected behavior; one long line per paragraph.
- Tests: find gaps by reading tests against code and coverage (100% even with `errors`
  never passed) and confirm each by reverting the code it guards in a whole-suite run
  (`-k` hides other guards). A new test must fail without its fix, under a timeout. After
  a test refactor, compare assertion counts with the base tree, then break a stub in both
  and compare pyright's error counts. Run mutation tests only when asked: one directory
  per mutant, first on `PYTHONPATH`, `.tox/py/bin/python -m pytest`, then `pyright` on
  that edit in `src/`; sweep the AST, widen sets, give survivors' inputs, no equivalents.
- Stubs: `tox -e pyright` only proves that the direct calls in `tests/` are accepted, so
  probe with `reveal_type()` and with calls that must pass or fail, variables as well as
  literals, and compare each with the runtime. pyright skips files under `.cache/` and
  reports "0 errors", so use a file in the repository root (`tox -e pyright -- <file>`)
  with one deliberate error as a control. `pyright --verifytypes uritools` needs
  `.tox/py/bin` first on `PATH`. Install no other tools: `mypy` is not run.
- Performance: ns per call against `urllib.parse`, the whole table from one run, with
  interpreter, machine, noise and every input named, as the benchmark script is scratch.
  Keep the table, with its date, while interpreter, machine and `src/` are unchanged
  (comments excepted: equal `ast.dump()`), and in a VM or on a machine in use (two runs
  disagree by more than 20%): say so and name the cells affected since. Before calling a
  moved figure a change, rerun it and the last release in the same session. Verify a
  proposed fast path by differential test.
- Docs promise only what is meant to last: leave implementation details unspecified, name
  the exact scope, and state a limit by what it excludes, never narrower than what works
  and is tested. A measured effect is hedged ("slightly faster"). Read comments and
  docstrings against the code; a stale example is a finding.
- Mark whatever could not be verified where it stands ("unmeasured", "not run on PyPy",
  "CI not run for this commit") and say why. Never state an unchecked claim as fact.
- This file and the review differ per branch: check after a rebase that both are still
  this branch's. A row goes once its fix is committed, or asked for with the review and
  named in its header (part of a fix may be kept). Keep this file within 100 lines.

## Maintainer Decisions (do not re-raise)

- The rules in `AGENTS.md` (*Code Style*, *Architecture Constraints*, *Boundaries*) are
  decided as well: a review does not question them. A decision without a test is a gap.
- `getscheme()` and `getfragment()` decode `bytes` input to `str` (the FIXME comments
  stay); `gethost()` returns `""` for an empty host with `default=None` (`"file:///"`),
  and an empty port makes `getport()` return the default.
- The port rule uses `lstrip(b"0123456789")`, as `.isdigit()` accepts Unicode digits. The
  `host` and `port` properties pay one Python-level call to share it; `_splitauthority()`
  stays a hand-synced copy, since it splits a plain string.
- `uricompose()` leaves `=` readable in query values, rejects a `querysep` other than
  `!$&'()*+,;:@/?` for any `query` (a string, too) rather than escaping it and writes
  `("", None)` as `=`, as RFC 3986 defines no names; RFC 6874 zones are not implemented.
- `_get_encoded()` keeps the default `lru_cache` size: callers cycling through more than
  128 `safe` values rebuild tables but stay bounded.
- The checks before `ipaddress` in `gethost()` and `_host()` (leading digit, `:` in the
  host) and before dot-segment removal in `getpath()` are fast paths, not redundant.
- An RFC 3986 fix may change results in any release without a "(potentially breaking
  change)" tag (`getpath()` in 7.0.1, `querysep` in 7.0.3), as `docs/index.rst` says.
- `check_error()` hides error tests from `pyright`; one `# type: ignore` stays, unscoped.
- `docs/index.rst` documents `DefragResult` and `SplitResult` twice (attribute tables
  under the functions, `autoclass` with `:members:` under "Structured Parse Results").
- A decision that a tagged release contradicts is stale: correct it and say so.
