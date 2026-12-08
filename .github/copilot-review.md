# Code Review — uritools 7.0.3

**Date:** 2026-12-08
**Reviewed:** `develop` at `396b7a6` ("Release 7.0.3."), local; `origin/develop` holds an
earlier version of the same commits without the two new tests in
`tests/test_encoding.py`. Four commits ahead of `master` (tagged `v7.0.2`), plus this
review commit. `__version__` is 7.0.3 and the newest changelog section is
`v7.0.3 (2026-12-08)`; the release is neither tagged nor on PyPI, where 7.0.2 is the
latest (checked 2026-12-08).

**CI status:** `tox -p auto` passes on CPython 3.14.4, the only interpreter on this
machine (61 passed with the `README.rst` and `docs/index.rst` doctests; `pyright` 1.1.414
0 errors, 0 warnings; Sphinx 9.2.0 `-W` clean). GitHub Actions: not run for the base
commit, which is not pushed; all nine jobs green for the pushed "Release 7.0.3.".
**Coverage:** 100% line and branch (`src/uritools/__init__.py`).

## Code — Potential Issues

| # | Priority | Location | Finding |
|---|----------|----------|---------|
| 1 | Info | `urijoin()` (627), `transform()` (422) against `getpath()` (302–323) | The two disagree on `%2E`: `urijoin("http://a/b/c/d", "%2E%2E/x")` returns `http://a/b/c/%2E%2E/x`, whose `getpath()` is `/b/x`. Literal removal is what RFC 3986 5.2.4 specifies, so this needs a decision or a sentence in the docs, not necessarily code. |

## Performance

Hot-path costs on CPython 3.14.4, ns per call, best of 7 (`timeit`, 100 000 calls per
repeat; 10 000 for 1 KiB), bare metal (Core Ultra 7 155H), pinned to one core with
`taskset`, one run on 2026-12-08 with the same `src/`; a second run agreed within 10%, so
ratios below 1.2 mean nothing. `urllib.parse` is the reference where a counterpart exists
(`urlsplit()` after `clear_cache()`, call included; a cached input takes 49 ns). Inputs:
`URI = "http://user@example.com:8042/over/there/index.html?name=ferret&x=1#nose"` and its
`urisplit()` result; hosts `192.168.1.1` and `[2001:db8::1]`; paths
`/a/b/../c/./d/index.html`, `/over/there/my%20index.html`, `/a/b/%2E%2E/c/index.html`;
`urijoin()` of `http://a/b/c/d;p?q` with `../g`, `#s`, `http://x/y`; `uriencode()` of
`"hello world"`, `("The quick brown fox jumps over the lazy dog. " * 23)[:1024]` and
`"äöü€" * 16`; `uridecode()` of `over/there/index.html` and `a%20b%20c%20d%20e%20f`;
`uricompose()` with `"http", host="example.com", path="/over/there"`,
`query={"name": "ferret", "x": "1"}` and `*urisplit(URI)`.

| Operation | `uritools` | `urllib.parse` |
|---|---|---|
| `urisplit(URI)` (regex 490 + namedtuple 130) | 720 | 1800 |
| `geturi()` / `uriunsplit()` | 290 / 540 | 550 / 500 |
| `uridefrag(URI)` | 220 | 1600 |
| `host` / `port` properties | 180 / 180 | – |
| `gethost()` registered name / IPv4 / IPv6 | 620 / 1200 / 1600 | 260 / 230 / 280 |
| `getport()` / `getscheme()` / `getquery()` | 240 / 66 / 300 | 260 / – / – |
| `getpath()` plain / dot-segments / one `%20` / `%2E%2E` segment | 350 / 880 / 700 / 1000 | – |
| `getquerylist()` / `getquerydict()` | 1500 / 1800 | 1000 / 1200 |
| `getauthority()` | 1300 | – |
| `urijoin()` relative path / fragment / absolute | 2200 / 1700 / 2000 | 2300 / 1900 / 2200 |
| `uriencode()` 11 chars / 1 KiB / 64 chars UTF-8 | 440 / 14000 / 2500 | 620 / 19000 / 3100 |
| `uridecode()` no escapes / 5 escapes | 290 / 1000 | 76 / 1700 |
| `uricompose()` scheme+host+path / query dict / all components | 3000 / 4000 / 4900 | 380 / 1500 / – |

| # | Priority | Location | Finding |
|---|----------|----------|---------|
| 1 | Info | `uridecode()` (lines 92–108) | A string without `%` still goes through `split`, `join` and the codec round trip: 290 ns against 41 ns for `encode().decode()` alone and 76 ns for `urllib.parse.unquote()`. A `"%" not in uristring` fast path must keep the round trip, since `uridecode("ü", encoding="ascii")` raises today. |
| 2 | Info | `isuri()` and the other classifiers (lines 639–666) | Each runs a full `urisplit()` (830 ns in all) to read one component; a scheme regex alone takes 94 ns. Fine unless called in bulk. |

## Type Stubs

| # | Priority | Finding |
|---|----------|---------|
| 1 | Info | `SplitResult` (line 99): `SplitResult("a", None, "", None, None).geturi()` type-checks as `str` and raises `AttributeError` (`_COLON`), as do `getpath()`, `host` and `transform()`: the constants live in the two subclasses, which the stubs leave out. |
| 2 | Info | `getauthority()` (117–149), `getquerydict()` (243–263), defaults: `default` is `tuple[Any, Any, Any]`, while the runtime takes any three-item sequence (`[None, "localhost", 80]` works and is rejected). `getquerydict()` is declared `dict` and returns a `defaultdict`: `result["missing"]` is `[]` and adds the key. Every default is written `...`, so an editor shows `encoding: str = ...` and not `"utf-8"`. |

## Tests — Gaps

| # | Priority | Finding |
|---|----------|---------|
| 1 | Low | `getpath()` (lines 306–323), `_DOT_UPPER`, `_DOT_LOWER`: No test separates the two dot-segment passes: skipping the `%2E` replacement before decoding passes every test. `/a/b%2Fc/%2E%2E/d` must give `/a/d` (the mutant gives `/a/b/d`), and `%2E%2Fa` must give `a`, where only the pass after decoding removes the dot-segment. |
| 2 | Low | `__all__` (17–35), `GEN_DELIMS`, `SUB_DELIMS`, `RESERVED` (49–51): No test imports `*` or compares `__all__`. A misspelled entry, in the module or the stub, only draws a `pyright` warning (`reportUnsupportedDunderAll`), which fails neither `tox` nor CI, and a missing one passes everything. `GEN_DELIMS` and `SUB_DELIMS` are never referenced and `RESERVED` is only compared with itself: any character can be deleted from `GEN_DELIMS`, and `9` from `UNRESERVED` (57), since no test encodes a string that contains it. |

## Docs

| # | Priority | Finding |
|---|----------|---------|
| 1 | Low | `getpath()` docstring, `docs/index.rst`: Still only "Return the normalized decoded URI path."; neither says that `%2E` counts as `.` or that dot-segments are removed again after decoding. The change is user-visible and has a changelog entry, so it needs a sentence. |
| 2 | Low | `docs/index.rst` `uricompose()` (lines 117–122): Lists the `querysep` characters, but not what a mapping or sequence does to names and values: `querysep` and `#` are percent-encoded in both and `=` in names only, a `None` value leaves out the `=`, and an empty name with `None` becomes `=`. A reader cannot tell that `[("a=b", "c")]` gives `?a%3Db=c`. |
| 3 | Low | `gethost()` docstring (lines 262–266), `docs/index.rst` (lines 107–109): The `uricompose()` text says a zone identifier raises `ValueError` "as it does in" `SplitResult.gethost()`, but that docstring names neither this nor the IPvFuture `ValueError`. |
| 4 | Low | `README.rst` *Related Projects*: `rfc3987` last released 1.3.8 in July 2018; `rfc3986` 2.0.0 in January 2022 (PyPI, checked 2026-12-08). Listing an unmaintained package without a note misleads a reader choosing a library. |
| 5 | Low | `docs/index.rst` `SplitResult` attribute table: Empty `Index` cells for `userinfo`, `host`, `port` read as missing data; "n/a" or a footnote that these are properties, not tuple fields, removes the ambiguity. |
| 6 | Info | `README.rst` / `docs/index.rst` `urllib.parse` quote: Matches the CPython 3.14 source at `#L22` (checked 2026-12-08) but ends mid-paragraph without an ellipsis. |
