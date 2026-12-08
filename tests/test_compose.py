import unittest
from ipaddress import IPv4Address, IPv6Address, IPv6Network

from uritools import uricompose


class ComposeTest(unittest.TestCase):
    def check(self, uri, **kwargs):
        result = uricompose(**kwargs)
        self.assertEqual(
            uri, result, msg="%r != %r (kwargs=%r)" % (uri, result, kwargs)
        )

    def check_error(self, exception, message, **kwargs):
        with self.assertRaisesRegex(exception, message, msg="kwargs=%r" % kwargs):
            uricompose(**kwargs)

    def test_rfc3986(self):
        """uricompose test cases from [RFC3986] 3. Syntax Components"""
        self.check(
            "foo://example.com:42/over/there?name=ferret#nose",
            scheme="foo",
            authority="example.com:42",
            path="/over/there",
            query="name=ferret",
            fragment="nose",
        )
        self.check(
            "urn:example:animal:ferret:nose",
            scheme="urn",
            path="example:animal:ferret:nose",
        )
        self.check(
            "foo://example.com:42/over/there?name=ferret#nose",
            scheme=b"foo",
            authority=b"example.com:42",
            path=b"/over/there",
            query=b"name=ferret",
            fragment=b"nose",
        )
        self.check(
            "urn:example:animal:ferret:nose",
            scheme=b"urn",
            path=b"example:animal:ferret:nose",
        )

    def test_scheme(self):
        cases = [
            ("foo+bar:", "foo+bar"),
            ("foo+bar:", b"foo+bar"),
            ("foo+bar:", "FOO+BAR"),
            ("foo+bar:", b"FOO+BAR"),
            ("a1+b.c-d:", "a1+b.c-d"),
            ("a1+b.c-d:", b"a1+b.c-d"),
        ]
        for uri, scheme in cases:
            self.check(uri, scheme=scheme)
        # invalid scheme
        for scheme in (
            "",
            b"",
            "foo:",
            b"foo:",
            "foo\n",
            b"foo\n",
            "\xf6lk\xfcrbis",
            b"\xf6lk\xfcrbis",
        ):
            self.check_error(ValueError, "Invalid scheme component", scheme=scheme)
        # invalid scheme type
        for scheme in (True, 42, 3.14):
            self.check_error(TypeError, "Invalid scheme type", scheme=scheme)

    def test_authority(self):
        cases = [
            ("", None),
            ("//", ""),
            ("//", b""),
            ("//example.com", "example.com"),
            ("//example.com", b"example.com"),
            ("//example.com", "example.com:"),
            ("//example.com", b"example.com:"),
            ("//user@example.com", "user@example.com"),
            ("//user@example.com", b"user@example.com"),
            ("//example.com:42", "example.com:42"),
            ("//example.com:42", b"example.com:42"),
            ("//example.com:1234567890", "example.com:1234567890"),
            ("//example.com:1234567890", b"example.com:1234567890"),
            ("//user@example.com:42", "user@example.com:42"),
            ("//user@example.com:42", b"user@example.com:42"),
            ("//user@127.0.0.1:42", "user@127.0.0.1:42"),
            ("//user@127.0.0.1:42", b"user@127.0.0.1:42"),
            ("//user@[::1]:42", "user@[::1]:42"),
            ("//user@[::1]:42", b"user@[::1]:42"),
            ("//user:c2VjcmV0@example.com", "user:c2VjcmV0@example.com"),
            ("//user:c2VjcmV0@example.com", b"user:c2VjcmV0@example.com"),
            ("//a!$&'()*+,;=b@c!$&'()*+,;=d", "a!$&'()*+,;=b@c!$&'()*+,;=d"),
            ("//a!$&'()*+,;=b@c!$&'()*+,;=d", b"a!$&'()*+,;=b@c!$&'()*+,;=d"),
            ("//foo%0Abar", "foo\nbar"),
            ("//foo%0Abar", b"foo\nbar"),
            ("//a%0Ab@example.com", "a\nb@example.com"),
            ("//a%0Ab@example.com", b"a\nb@example.com"),
            ("//example.com%3A42%0A", "example.com:42\n"),
            ("//example.com%3A42%0A", b"example.com:42\n"),
        ]
        for uri, authority in cases:
            self.check(uri, authority=authority)
        # invalid authority type
        for authority in (True, 42, 3.14, IPv6Address("::1")):
            self.check_error(TypeError, "Invalid authority type", authority=authority)

    def test_authority_kwargs(self):
        cases = [
            ("", [None, None, None]),
            ("//", [None, "", None]),
            ("//", [None, b"", None]),
            ("//example.com", [None, "example.com", None]),
            ("//example.com", [None, b"example.com", None]),
            ("//example.com", [None, "example.com", ""]),
            ("//example.com", [None, "example.com", b""]),
            ("//example.com", [None, b"example.com", b""]),
            ("//user@example.com", ["user", "example.com", None]),
            ("//user@example.com", [b"user", "example.com", None]),
            ("//user@example.com", [b"user", b"example.com", None]),
            ("//example.com:42", [None, "example.com", "42"]),
            ("//example.com:42", [None, b"example.com", "42"]),
            ("//example.com:42", [None, b"example.com", b"42"]),
            ("//example.com:42", [None, "example.com", 42]),
            ("//example.com:42", [None, b"example.com", 42]),
            ("//user@example.com:42", ["user", "example.com", "42"]),
            ("//user@example.com:42", [b"user", "example.com", "42"]),
            ("//user@example.com:42", [b"user", b"example.com", "42"]),
            ("//user@example.com:42", [b"user", b"example.com", b"42"]),
            ("//user@example.com:42", ["user", "example.com", 42]),
            ("//user@example.com:42", [b"user", "example.com", 42]),
            ("//user@example.com:42", [b"user", b"example.com", 42]),
            ("//user@127.0.0.1:42", ["user", "127.0.0.1", 42]),
            ("//user@127.0.0.1:42", ["user", b"127.0.0.1", 42]),
            ("//user@127.0.0.1:42", [b"user", b"127.0.0.1", 42]),
            ("//user@127.0.0.1:42", ["user", IPv4Address("127.0.0.1"), 42]),
            ("//user@127.0.0.1:42", [b"user", IPv4Address("127.0.0.1"), 42]),
            ("//user@[::1]:42", ["user", "::1", 42]),
            ("//user@[::1]:42", ["user", b"::1", 42]),
            ("//user@[::1]:42", [b"user", b"::1", 42]),
            ("//user@[::1]:42", ["user", "[::1]", 42]),
            ("//user@[::1]:42", ["user", b"[::1]", 42]),
            ("//user@[::1]:42", [b"user", b"[::1]", 42]),
            ("//user@[::1]:42", ["user", IPv6Address("::1"), 42]),
            ("//user@[::1]:42", [b"user", IPv6Address("::1"), 42]),
            ("//%5B%3A%3A1", [None, "[::1", None]),
            ("//%5B%3A%3A1", [None, b"[::1", None]),
        ]
        for uri, authority in cases:
            self.check(uri, authority=authority)
            userinfo, host, port = authority
            self.check(uri, userinfo=userinfo, host=host, port=port)
        # invalid authority value
        for authority in (
            [],
            ["foo"],
            [b"foo"],
            ["foo", "bar"],
            [b"foo", b"bar"],
            range(4),
        ):
            self.check_error(
                ValueError, "Invalid authority length", authority=authority
            )
        # invalid host type
        for host in (True, 42, 3.14, IPv6Network("2001:db00::0/24")):
            for kwargs in ({"authority": [None, host, None]}, {"host": host}):
                self.check_error(TypeError, "Invalid host type", **kwargs)
        # invalid host ip-literal, with a message from ipaddress
        for host in ("[foo]", b"[foo]"):
            for kwargs in ({"authority": [None, host, None]}, {"host": host}):
                self.check_error(ValueError, "", **kwargs)
        # RFC 3986 3.2.2: the IPvFuture version flag is case-insensitive
        for host in ("[v1.x]", "[V1.x]", b"[v1.x]", b"[V1.x]"):
            for kwargs in ({"authority": [None, host, None]}, {"host": host}):
                self.check_error(ValueError, "mechanism not supported", **kwargs)
        # RFC 3986 3.2.2: an IPv6address has no zone identifier
        for host in (
            "fe80::1%eth0",
            b"fe80::1%eth0",
            "[fe80::1%eth0]",
            b"[fe80::1%eth0]",
            "[fe80::1%25eth0]",
            b"[fe80::1%25eth0]",
            IPv6Address("fe80::1%eth0"),
        ):
            self.check_error(ValueError, "Zone identifier not supported", host=host)
        # invalid port value
        for port in (-1, "foo", b"foo", 3.14):
            for kwargs in ({"authority": [None, "", port]}, {"port": port}):
                self.check_error(ValueError, "Invalid port subcomponent", **kwargs)
        # invalid port type
        for port in ([1], (80,), {"port": 80}):
            for kwargs in ({"authority": [None, "", port]}, {"port": port}):
                self.check_error(TypeError, "Invalid port type", **kwargs)
        # invalid userinfo type
        for userinfo in (True, 42, 3.14):
            for kwargs in ({"authority": [userinfo, "", None]}, {"userinfo": userinfo}):
                self.check_error(TypeError, "Invalid URI string type", **kwargs)

    def test_authority_override(self):
        uri = "//user@example.com:42"
        cases = [
            (None, "user", "example.com", 42),
            (None, b"user", b"example.com", 42),
            ("", "user", "example.com", 42),
            (b"", b"user", b"example.com", 42),
            ("example.com", "user", None, 42),
            ("user@:42", None, "example.com", None),
            (b"", b"user", b"example.com", b"42"),
            (b"example.com", b"user", None, 42),
            (b"user@:42", None, b"example.com", None),
            (b"user@:42", None, "example.com", None),
            ("user@:42", None, b"example.com", None),
            (b"nobody@localhost:80", "user", b"example.com", "42"),
            ("nobody@localhost:80", b"user", "example.com", b"42"),
            (b"nobody@localhost:80", b"user", b"example.com", b"42"),
        ]
        for authority, userinfo, host, port in cases:
            self.check(
                uri, authority=authority, userinfo=userinfo, host=host, port=port
            )

    def test_host_lowercase(self):
        cases = [
            ("//hostname", "HostName"),
            ("//hostname", b"HostName"),
            ("//[2001:db8::1]", "[2001:DB8::1]"),
            ("//[2001:db8::1]", b"[2001:DB8::1]"),
            (
                "//uuid%3A228f0766-a241-4050-a7a8-2c153073e3d7",
                "UUID:228F0766-A241-4050-A7A8-2C153073E3D7",
            ),
            (
                "//uuid%3A228f0766-a241-4050-a7a8-2c153073e3d7",
                b"UUID:228F0766-A241-4050-A7A8-2C153073E3D7",
            ),
        ]
        for uri, host in cases:
            self.check(uri, host=host)

    def test_path(self):
        cases = [
            ("foo", "foo"),
            ("foo", b"foo"),
            ("foo+bar", "foo+bar"),
            ("foo+bar", b"foo+bar"),
            ("foo%20bar", "foo bar"),
            ("foo%20bar", b"foo bar"),
            ("./this:that", "this:that"),
            ("./this:that", b"this:that"),
            ("./this:that/", "this:that/"),
            ("./this:that/", b"this:that/"),
            ("foo/this:that", "foo/this:that"),
            ("foo/this:that", b"foo/this:that"),
            ("foo@bar", "foo@bar"),
            ("foo@bar", b"foo@bar"),
            ("!$&'()*+,;=", "!$&'()*+,;="),
            ("!$&'()*+,;=", b"!$&'()*+,;="),
        ]
        for uri, path in cases:
            self.check(uri, path=path)
        # invalid path with authority
        for path in ("foo", b"foo"):
            self.check_error(
                ValueError,
                "Invalid path with authority component",
                authority="auth",
                path=path,
            )
        # invalid path without authority
        for path in ("//", b"//", "//foo", b"//foo"):
            self.check_error(
                ValueError, "Invalid path without authority component", path=path
            )
        # invalid path type
        for path in (None, True, 42, 3.14, ["foo"]):
            self.check_error(TypeError, "Invalid URI string type", path=path)

    def test_query(self):
        cases = [
            ("?", ""),
            ("?", b""),
            ("?", []),
            ("?", {}),
            ("?name", "name"),
            ("?name", b"name"),
            ("?name", [("name", None)]),
            ("?name", [(b"name", None)]),
            ("?name", {"name": None}),
            ("?name", {b"name": None}),
            ("?=", [("", "")]),
            ("?=", [(b"", b"")]),
            ("?=", [("", None)]),
            ("?=", [(b"", None)]),
            ("?=", {"": None}),
            ("?=", {b"": None}),
            ("?name=foo", "name=foo"),
            ("?name=foo", b"name=foo"),
            ("?name=foo", [("name", "foo")]),
            ("?name=foo", [("name", b"foo")]),
            ("?name=foo", [(b"name", b"foo")]),
            ("?name=foo", {"name": "foo"}),
            ("?name=foo", {"name": b"foo"}),
            ("?name=foo", {"name": ["foo"]}),
            ("?name=foo", {"name": [b"foo"]}),
            ("?name=foo", {b"name": b"foo"}),
            ("?name=foo", {b"name": [b"foo"]}),
            ("?name=42", [("name", 42)]),
            ("?name=42", [(b"name", 42)]),
            ("?name=42", {"name": 42}),
            ("?name=42", {b"name": 42}),
            ("?name=42", {"name": [42]}),
            ("?name=42", {b"name": [42]}),
            ("?name=foo&type=bar", [("name", "foo"), ("type", "bar")]),
            ("?name=foo&type=bar", [(b"name", b"foo"), (b"type", b"bar")]),
            ("?name=foo&type=bar", {"name": "foo", "type": "bar"}),
            ("?name=foo&type=bar", {b"name": b"foo", b"type": b"bar"}),
            ("?name=foo&name=bar", [("name", "foo"), ("name", "bar")]),
            ("?name=foo&name=bar", [(b"name", b"foo"), (b"name", b"bar")]),
            ("?name=foo&name=bar", {"name": ["foo", "bar"]}),
            ("?name=foo&name=bar", {b"name": [b"foo", b"bar"]}),
            ("?name=a/b/c", {"name": "a/b/c"}),
            ("?name=a/b/c", {b"name": b"a/b/c"}),
            ("?name=a:b:c", {"name": "a:b:c"}),
            ("?name=a:b:c", {b"name": b"a:b:c"}),
            ("?name=a?b?c", {"name": "a?b?c"}),
            ("?name=a?b?c", {b"name": b"a?b?c"}),
            ("?name=a@b@c", {"name": "a@b@c"}),
            ("?name=a@b@c", {b"name": b"a@b@c"}),
            ("?name=a;b;c", {"name": "a;b;c"}),
            ("?name=a;b;c", {b"name": b"a;b;c"}),
            ("?!$&'()*+,;=", "!$&'()*+,;="),
            ("?!$&'()*+,;=", b"!$&'()*+,;="),
            ("?!$'()*+,;:@/?=!$'()*+,;:@/?", [("!$'()*+,;:@/?", "!$'()*+,;:@/?")]),
            ("?!$'()*+,;:@/?=!$'()*+,;:@/?", [(b"!$'()*+,;:@/?", b"!$'()*+,;:@/?")]),
            ("?name=a%23b%23c", {"name": "a#b#c"}),
            ("?name=a%23b%23c", {b"name": b"a#b#c"}),
            ("?name=a%26b%26c", {"name": "a&b&c"}),
            ("?name=a%26b%26c", {b"name": b"a&b&c"}),
            ("?a%3Db=c", [("a=b", "c")]),
            ("?a%3Db=c", [(b"a=b", b"c")]),
            ("?a%3Db=c", {"a=b": "c"}),
            ("?a%3Db=c", {b"a=b": b"c"}),
            ("?a%3Db", [("a=b", None)]),
            ("?a%3Db", [(b"a=b", None)]),
            ("?name=a=b=c", {"name": "a=b=c"}),
            ("?name=a=b=c", {b"name": b"a=b=c"}),
        ]
        for uri, query in cases:
            self.check(uri, query=query)
        # invalid query type
        self.check_error(TypeError, "Invalid query type", query=0)
        # invalid query item, with a message from the interpreter
        self.check_error(TypeError, "", query=[1])

    def test_query_sep(self):
        cases = [
            ("&", "?x=foo&y=bar", [("x", "foo"), ("y", "bar")]),
            ("&", "?x=foo&y=bar", [(b"x", b"foo"), (b"y", b"bar")]),
            (";", "?x=foo;y=bar", [("x", "foo"), ("y", "bar")]),
            (";", "?x=foo;y=bar", [(b"x", b"foo"), (b"y", b"bar")]),
            ("&", "?x=foo;y=bar", [("x", "foo;y=bar")]),
            ("&", "?x=foo;y=bar", [(b"x", b"foo;y=bar")]),
            (";", "?x=foo&y=bar", [("x", "foo&y=bar")]),
            (";", "?x=foo&y=bar", [(b"x", b"foo&y=bar")]),
            (";", "?x=foo&y=bar", "x=foo&y=bar"),
            (";", "?x=foo&y=bar", b"x=foo&y=bar"),
        ]
        for sep, uri, query in cases:
            self.check(uri, query=query, querysep=sep)
        for sep in "!$&'()*+,;:@/?":
            esc = "%%%02X" % ord(sep)
            uri = "?a" + esc + "=b" + esc + sep + "c=d"
            items = [("a" + sep, "b" + sep), ("c", "d")]
            bitems = [(name.encode(), value.encode()) for name, value in items]
            for query in (items, dict(items), bitems, dict(bitems)):
                self.check(uri, query=query, querysep=sep)
        errors = [
            (ValueError, "Invalid separator character", '=#%[]aZ0-._~ "<>\\^`{|}\xe9'),
            (ValueError, "Invalid separator length", ("", "&&", ";=", "&amp;")),
            (TypeError, "Invalid separator type", (None, 0, b"&", ["&"])),
        ]
        for exception, message, seps in errors:
            for sep in seps:
                for query in ([("x", "foo")], {"x": "foo"}, "x=foo", b"x=foo"):
                    self.check_error(exception, message, query=query, querysep=sep)
                self.check_error(exception, message, querysep=sep)

    def test_encoding(self):
        cases = [
            ("//%E4@example.com", {"userinfo": "\xe4", "host": "example.com"}),
            ("//%E4@example.com", {"userinfo": b"\xe4", "host": b"example.com"}),
            ("/%E4", {"path": "/\xe4"}),
            ("/%E4", {"path": b"/\xe4"}),
            ("?name=%E4", {"query": "name=\xe4"}),
            ("?name=%E4", {"query": b"name=\xe4"}),
            ("?name=%E4", {"query": {"name": "\xe4"}}),
            ("?name=%E4", {"query": {b"name": b"\xe4"}}),
            ("?name=%E4", {"query": [("name", "\xe4")]}),
            ("?name=%E4", {"query": [(b"name", b"\xe4")]}),
            ("#%E4", {"fragment": "\xe4"}),
            ("#%E4", {"fragment": b"\xe4"}),
        ]
        for uri, kwargs in cases:
            self.check(uri, encoding="latin-1", **kwargs)
        # host is always encoded as UTF-8
        self.check("//%C3%A4", host="\xe4", encoding="latin-1")
        self.check("//%C3%A4", host=b"\xc3\xa4", encoding="latin-1")
        # bytes components are not affected by encoding
        self.check("/%C3%A4", path=b"/\xc3\xa4", encoding="latin-1")
        # characters not representable in encoding
        self.check_error(UnicodeEncodeError, "", path="/\u20ac", encoding="latin-1")

    def test_fragment(self):
        cases = [
            ("", None),
            ("#", ""),
            ("#", b""),
            ("#nose", "nose"),
            ("#nose", b"nose"),
            ("#foo%20bar", "foo bar"),
            ("#foo%20bar", b"foo bar"),
            ("#a/b?c:d@e", "a/b?c:d@e"),
            ("#a/b?c:d@e", b"a/b?c:d@e"),
            ("#!$&'()*+,;=", "!$&'()*+,;="),
            ("#!$&'()*+,;=", b"!$&'()*+,;="),
            ("#a%23b", "a#b"),
            ("#a%23b", b"a#b"),
            ("#%C3%A4", "\xe4"),
            ("#%C3%A4", b"\xc3\xa4"),
        ]
        for uri, fragment in cases:
            self.check(uri, fragment=fragment)
        # invalid fragment type
        for fragment in (True, 42, 3.14, ["nose"]):
            self.check_error(TypeError, "Invalid URI string type", fragment=fragment)
