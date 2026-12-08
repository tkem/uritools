# uritools

RFC 3986 URI parsing, classification and composition, replacing the most-used parts of
`urllib.parse`. Pure Python ≥ 3.11, no runtime dependencies, `src/` layout, one module
(`src/uritools/__init__.py`), inline type stubs (`__init__.pyi`, `py.typed`). Single
maintainer; `master` is the release branch, `develop` prepares the next release, rebased
onto `master`, and takes PRs and Dependabot. Reviews: `.github/copilot-instructions.md`.

## Commands

Run everything through `tox`, never bare `pytest`, `ruff` or `pyright` (tests import the
installed copy, which only `tox` rebuilds from `src/`):

```bash
tox -p auto                                  # all environments, as CI does
tox -e py -- tests/test_split.py -k ipv6     # tests; posargs go to pytest
tox -e pyright,ruff,ruff-format,docs         # stubs, lint, format, Sphinx -W (network)
```

`tox -e py` also doctests `README.rst` and `docs/index.rst` (`--doctest-glob=*.rst`). CI
(GitHub Actions, every push and PR, with Codecov) runs CPython 3.11–3.15, free-threaded
3.13t–3.15t and PyPy 3.11 (locally `tox -e pypy311`, with that release from
`downloads.python.org/pypy` on `PATH` for that run only, as it shadows `python3.11`);
without `gh`, list runs via `api.github.com/repos/tkem/uritools/actions/runs` and read job
logs, which need a login there, with the GitHub MCP `get_job_logs`. Green means: all tests
pass, 100% line and branch coverage, `ruff` clean, `pyright` 0 errors and 0 warnings (`tox`
does not fail on warnings, so check; `reportUnnecessaryTypeIgnoreComment` is an error).

## Code Style

- Every public function takes `str` or `bytes` and raises `TypeError` for anything else,
  never a leaked `AttributeError`. Dispatch on the input (`isinstance(uristring, bytes)`
  picks `SplitResultBytes`, else `SplitResultString`); apply a change to **both** paths.
- No annotations or `typing` imports in `.py` files, except the `SplitResult` constants
  for `pyright`. Stubs: `str` overloads before `bytes` ones, a non-`None` `default` apart
  (it narrows), `encoding: None` keyword-only and, after a required one, positional.
- Narrow with `assert isinstance(...)` / `assert ... is not None` rather than
  `# type: ignore`; `src/` has none and no file pragma. Tests pass deliberately invalid
  types through `check_error()`, or add `# type: ignore` only where `pyright` flags it.
- Docstrings name types in prose (":class:`int`, or `default` if ..."), not in signatures.
  Multi-line code comments are full sentences. Error messages are capitalized sentences
  without a period (`"Invalid port subcomponent"`, `"Invalid host type: %r" % type(host)`).
- Keep `urisplit()` and `uriencode()` free of avoidable Python-level calls: per-`safe`
  lookup tables come from `_get_encoded()` (`functools.lru_cache`, default `maxsize`).
  The "`:` present and digits-only tail is the port" rule lives in two places that
  change together: `SplitResult.__hostport()` (`host`/`port`) and `_splitauthority()`.
- Docs (`docs/index.rst`, doctested): wrap prose at column 70, two spaces after a sentence,
  no semicolons, directive bodies indented 3 spaces, single backticks for parameters,
  `:class:`/`:func:`/`:meth:`/`:const:` roles for objects; `README.rst` examples match.

## Architecture Constraints

- Results are `namedtuple` subclasses: tuple access and the `get*()` methods both stay.
  `get*()` methods return `str` (or `ipaddress` objects) unless `encoding=None`.
- `uricompose()` returns `str`; a `str` host is always encoded as UTF-8; a string
  `authority` is split by `_splitauthority()` (last `@`, then a trailing `:` + ASCII
  digits), no regex. A query mapping or sequence encodes `querysep` (one of
  `!$&'()*+,;:@/?`, or `ValueError`) and `#` in names and values, `=` in names only, and
  writes `("", None)` as `=`, for `getquerylist()`.
- Percent-encoding uses uppercase hex; safe sets per component (`_SAFE_QUERY_NAME`, ...).
- IP literals go through `ipaddress`; output is bracketed and compressed; IPvFuture
  (`v`/`V` flag) and IPv6 zone identifiers (`scope_id`) are rejected with `ValueError`.
- Schemes are case-insensitive: `getscheme()` lowercases, non-strict `urijoin()`
  compares lowered; `uricompose()` produces lowercase.
- The `host` property mirrors `port`: a digits-only authority (`//12345`) is a host.
- `getpath()` counts `%2E` as `.` and removes dot-segments before and after decoding (a
  decoded `%2F` separates segments); `urijoin()` removes literal dot-segments only.

## Testing

- `unittest.TestCase` with a `check()` helper; each `str` input has an all-`bytes` twin
  (keys, values); RFC 3986 examples in `test_rfc3986*()`, edge cases in `test_abnormal()`.
- New behavior needs tests and, if user-visible, docs (`docs/index.rst`). Assert wrong
  types (`TypeError`) and values (`ValueError`) by message; cover defaults by omission.
- Verify a parser refactor against the old implementation with a differential test first.
- Performance: `timeit`, best of 7, on one pinned core (`taskset`), never in a VM, against
  a worktree of the previous release; never trade documented semantics for speed. Scratch
  files: `.cache/tmp/` in the workspace, never `/tmp` or a top-level `tmp/`; delete after.

## Boundaries

- Never edit `CHANGELOG.rst` or bump `__version__` unless the maintainer asks; both change
  only in a `Prepare vX.Y.Z.` / `Release vX.Y.Z.` commit, which dates the changelog section.
- Never add submodules, runtime dependencies, or names to `__all__`; never rename
  `SplitResultBytes` / `SplitResultString` (semi-private by decision).
- Feature requests are not accepted; bug reports require the latest release.
- Do not re-raise the *Maintainer Decisions* in `.github/copilot-instructions.md`.
- `setuptools-scm` ships every tracked file: exclude non-distribution ones in `MANIFEST.in`.

## Git

- Commit subjects are one imperative sentence ending with a period (`Fix RTD version
  handling.`). PRs reference an open issue (except trivial fixes), initially in separate
  commits to reproduce it (may be squash-merged): `Fix`/`Tests for`/`Docs for #123: ...`.
- A new Python version goes into the CI matrix and the `pyproject.toml` classifiers;
  dropping one bumps `requires-python` and is a major release.
- `develop` is amended until release: cite commits by subject, never a hash off the branch.
- Run `tox -p auto` before pushing. Never change this file or the `.github/copilot-*`
  files in a code PR; they get a PR of their own. Keep this file under 100 lines.
