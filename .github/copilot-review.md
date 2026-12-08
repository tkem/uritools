# Code Review — uritools 7.0.3

**Date:** 2026-12-09
**Reviewed:** `99e2167` ("Update copilot instructions and review.", tagged `v7.0.3`, the
same commit as `master`), plus this review commit; `develop` and `origin/develop` are one
commit ahead of it with an earlier version of this review. `__version__` is 7.0.3 and
the newest changelog section is `v7.0.3 (2026-12-08)`; the release is tagged and on PyPI
(checked 2026-12-09).

**CI status:** `tox -p auto` passes on CPython 3.14.4, the only interpreter on this
machine (61 passed with the `README.rst` and `docs/index.rst` doctests; `pyright` 1.1.414
0 errors, 0 warnings; Sphinx 9.2.0 `-W` clean). GitHub Actions: all nine jobs green for
the base commit on `develop`, `master` and the `v7.0.3` tag.
**Coverage:** 100% line and branch (`src/uritools/__init__.py`).

## Code — Potential Issues

| # | Priority | Location | Finding |
|---|----------|----------|---------|
| 1 | Low | `_authority()` (lines 710–713) | `uricompose(host=ipaddress.IPv4Interface("1.2.3.4/24"))` returns `//1.2.3.4/24`, where the prefix length has become the path, and an `IPv6Interface` gives `//[::1/64]`, which `gethost()` rejects. Both classes subclass the address classes, so the stubs accept them, too. Raising `TypeError` as for a network passes every test at no measurable cost. Not a regression: 4.0.0 does the same. |
| 2 | Info | `transform()` (422), `__remove_dot_segments()` (466) | A path without a root keeps its leading `..`: `urijoin("a:b", "../c")` returns `a:../c` and `urijoin("http://a/b", "y:../g")` returns `y:../g`, where RFC 3986 5.2.4 gives `a:c` and `y:g`. The tests demand that for a relative base (`urijoin("foo", "../bar")` is `../bar`), but not for a URI with a scheme. With a rooted base path and a relative reference, random references agree with a literal implementation of 5.2. |
| 3 | Info | `urijoin()` (627), `transform()` (422) against `getpath()` (302–323) | The two disagree on `%2E`: `urijoin("http://a/b/c/d", "%2E%2E/x")` returns `http://a/b/c/%2E%2E/x`, whose `getpath()` is `/b/x`. Literal removal is what RFC 3986 5.2.4 specifies, so this needs a decision or a sentence in the docs, not necessarily code. |
| 4 | Info | `gethost()` (288) against `_host()` (763) | Case is folded differently: `uricompose(host="ÉX")` returns `//%C3%89x`, lowercasing ASCII only, while `gethost()` of that returns `éx` (`str.lower()` after decoding). Two hosts that `gethost()` reports as equal compose to different URIs. |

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
| 1 | Low | `getpath()` (lines 306–323), `_DOT_UPPER`, `_DOT_LOWER`: No test separates the two dot-segment passes: skipping the `%2E` replacement before decoding passes every test. `/a/b%2Fc/%2E%2E/d` must give `/a/d` (the mutant gives `/a/b/d`), and `%2E%2Fa` must give `a`, where only the pass after decoding removes the dot-segment. The lowercase `%2e` replacement can be dropped alone, too. |
| 2 | Low | `__all__` (17–35), `GEN_DELIMS`, `SUB_DELIMS`, `RESERVED` (49–51): No test imports `*` or compares `__all__`. A misspelled entry, in the module or the stub, only draws a `pyright` warning (`reportUnsupportedDunderAll`), which fails neither `tox` nor CI, and a missing one passes everything. `GEN_DELIMS` and `SUB_DELIMS` are never referenced and `RESERVED` is only compared with itself: any character can be deleted from `GEN_DELIMS`, and `9` from `UNRESERVED` (57), since no test encodes a string that contains it. |
| 3 | Low | `uriencode()`, `uridecode()` (67–69, 84–106) and every `get*()` method: No test passes `errors`, so it can be dropped from each of the 14 calls that forward it: `uridecode(b"%FF", errors="replace")` must give `"\ufffd"`. No test decodes a lowercase escape (`uridecode("%c3%b6")` must give `ö`) or a string with a raw non-ASCII character (`uridecode("ö")`), or encodes byte `0xFF`, the last table entry. The documented ASCII rules are untested, too: `uridecode("ä", encoding=None)` and `uriencode("a", safe="ä")` must raise `UnicodeEncodeError`. |
| 4 | Low | `_splitauthority()` (688–700), `uricompose()` (845–849): Nothing tests that a string authority is split at its last `@`, that a digits-only one is a host (`uricompose(authority="12345")` must give `//12345`), or that an empty `userinfo` or `port` keyword overrides the authority. `uricompose(authority="a@b@c")` must give `//a%40b@c`, `uricompose(authority="user@host", userinfo="")` `//@host` and `uricompose(authority="host:80", port="")` `//host`. |
| 5 | Low | Safe sets (673–678), `_querylist()` (784): The tests catch a character missing from a safe set, but not one too many: `@` can be added for host and userinfo, `/` for userinfo, `?`, `%`, `[` and `]` for the path, `[` and `]` for the query and `%` for the fragment. `uricompose(path="/a?b")` must give `/a%3Fb` and `uricompose(userinfo="a/b", host="h")` `//a%2Fb@h`. Nor is `uricompose(host="a]")` (`//a%5D`) tested, or a path starting with `//` after an authority (`uricompose(authority="h", path="//x")` must give `//h//x`). Query names also ignore `encoding` unnoticed: `uricompose(query=[("ä", "ö")], encoding="latin-1")` must give `?%E4=%F6`. |
| 6 | Low | Scheme syntax in `_RE` (522, 559) and `_SCHEME_RE` (670): No test splits a scheme that contains `+`, `-`, `.` or a digit, or a prefix that starts with a digit: `urisplit("svn+ssh://h").scheme` must be `svn+ssh` and `urisplit("1a:b")` must have no scheme, in `str` and `bytes`. `uricompose(scheme="1a")` must raise `ValueError`. |
| 7 | Low | Port rule in `__hostport()` (191), `_splitauthority()` (697), `_authority()` (726): The decision against `.isdigit()` has no test. `urisplit("//h:\u0663").port` must be `None`, `uricompose(authority="h:\u0663")` must give `//h%3A%D9%A3` and `uricompose(host="h", port="\u0663")` must raise `ValueError`. |
| 8 | Low | `transform()` (434, 437): Dot-segment removal can be dropped for a reference with its own scheme or authority. `urijoin("http://a/b", "x:/a/../c")` must give `x:/c` and `urijoin("http://a/b", "//h/a/../c")` `http://h/c`. A reference with a scheme is never joined to a base without one: `urijoin("/a/b", "x:c")` must give `x:c`. |
| 9 | Low | `isabspath()` (399–403), `uridefrag()` (592–594): `isabspath()` can ignore the scheme or the authority, as the table in `tests/test_classify.py` has neither `s:/p` nor `//n/p`: both must be `False`. In `uridefrag()`, `partition` can become `rpartition`: `uridefrag("a#b#c")` must give `("a", "b#c")`. |
| 10 | Info | `__slots__` (114, 144), `getauthority()` (240): Both `__slots__` lines can be deleted, as nothing checks that `urisplit("a").__dict__` raises `AttributeError`. A `default` longer than three items is not tested: `getauthority(default=(1, 2, 3, 4))` must raise `ValueError`. |

## Docs

| # | Priority | Finding |
|---|----------|---------|
| 1 | Low | `getpath()` docstring, `docs/index.rst`: Still only "Return the normalized decoded URI path."; neither says that `%2E` counts as `.` or that dot-segments are removed again after decoding. The change is user-visible and has a changelog entry, so it needs a sentence. |
| 2 | Low | `docs/index.rst` `uricompose()` (lines 117–122): Lists the `querysep` characters, but not what a mapping or sequence does to names and values: `querysep` and `#` are percent-encoded in both and `=` in names only, a `None` value leaves out the `=`, and an empty name with `None` becomes `=`. A reader cannot tell that `[("a=b", "c")]` gives `?a%3Db=c`. |
| 3 | Low | `gethost()` docstring (lines 262–266), `docs/index.rst` (lines 107–109): The `uricompose()` text says a zone identifier raises `ValueError` "as it does in" `SplitResult.gethost()`, but that docstring names neither this nor the IPvFuture `ValueError`, nor that a registered name comes back in lowercase. |
| 4 | Low | `README.rst` *Related Projects*: `rfc3987` last released 1.3.8 in July 2018; `rfc3986` 2.0.0 in January 2022 (PyPI, checked 2026-12-08). Listing an unmaintained package without a note misleads a reader choosing a library. |
| 5 | Low | `docs/index.rst` `SplitResult` attribute table: Empty `Index` cells for `userinfo`, `host`, `port` read as missing data; "n/a" or a footnote that these are properties, not tuple fields, removes the ambiguity. |
| 6 | Info | `README.rst` / `docs/index.rst` `urllib.parse` quote: Matches the CPython 3.14 source at `#L22` (checked 2026-12-08) but ends mid-paragraph without an ellipsis. |
