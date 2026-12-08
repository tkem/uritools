import ipaddress
import unittest

from uritools import uricompose


class ComposeTest(unittest.TestCase):
    def check(self, uri, **kwargs):
        result = uricompose(**kwargs)
        self.assertEqual(
            uri, result, msg="%r != %r (kwargs=%r)" % (uri, result, kwargs)
        )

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
            with self.assertRaisesRegex(
                ValueError, "Invalid scheme component", msg="scheme=%r" % scheme
            ):
                uricompose(scheme=scheme)
        # invalid scheme type
        for scheme in (True, 42, 3.14):
            with self.assertRaisesRegex(
                TypeError, "Invalid scheme type", msg="scheme=%r" % scheme
            ):
                uricompose(scheme=scheme)  # type: ignore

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
        for authority in (True, 42, 3.14, ipaddress.IPv6Address("::1")):
            with self.assertRaisesRegex(
                TypeError, "Invalid authority type", msg="authority=%r" % authority
            ):
                uricompose(authority=authority)  # type: ignore

    def test_authority_kwargs(self):
        from ipaddress import IPv4Address, IPv6Address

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
            with self.assertRaisesRegex(
                ValueError, "Invalid authority length", msg="authority=%r" % authority
            ):
                uricompose(authority=authority)
        # invalid host type
        for host in (True, 42, 3.14, ipaddress.IPv6Network("2001:db00::0/24")):
            with self.assertRaisesRegex(
                TypeError, "Invalid host type", msg="host=%r" % host
            ):
                uricompose(authority=[None, host, None])  # type: ignore
            with self.assertRaisesRegex(
                TypeError, "Invalid host type", msg="host=%r" % host
            ):
                uricompose(host=host)  # type: ignore
        # invalid host ip-literal
        for host in ("[foo]", b"[foo]", "[v1.x]", b"[v1.x]", "[V1.x]", b"[V1.x]"):
            with self.assertRaises(ValueError, msg="host=%r" % host):
                uricompose(authority=[None, host, None])
            with self.assertRaises(ValueError, msg="host=%r" % host):
                uricompose(host=host)
        # RFC 3986 3.2.2: the IPvFuture version flag is case-insensitive
        for host in ("[v1.x]", "[V1.x]", b"[v1.x]", b"[V1.x]"):
            with self.assertRaisesRegex(ValueError, "mechanism not supported"):
                uricompose(host=host)
        # RFC 3986 3.2.2: an IPv6address has no zone identifier
        for host in (
            "fe80::1%eth0",
            b"fe80::1%eth0",
            "[fe80::1%eth0]",
            b"[fe80::1%eth0]",
            "[fe80::1%25eth0]",
            b"[fe80::1%25eth0]",
            ipaddress.IPv6Address("fe80::1%eth0"),
        ):
            with self.assertRaisesRegex(ValueError, "Zone identifier not supported"):
                uricompose(host=host)
        # invalid port value
        for port in (-1, "foo", b"foo", 3.14):
            with self.assertRaisesRegex(
                ValueError, "Invalid port subcomponent", msg="port=%r" % port
            ):
                uricompose(authority=[None, "", port])  # type: ignore
            with self.assertRaisesRegex(
                ValueError, "Invalid port subcomponent", msg="port=%r" % port
            ):
                uricompose(port=port)  # type: ignore
        # invalid port type
        for port in ([1], (80,), {"port": 80}):
            with self.assertRaisesRegex(
                TypeError, "Invalid port type", msg="port=%r" % port
            ):
                uricompose(authority=[None, "", port])  # type: ignore
            with self.assertRaisesRegex(
                TypeError, "Invalid port type", msg="port=%r" % port
            ):
                uricompose(port=port)  # type: ignore
        # invalid userinfo type
        for userinfo in (True, 42, 3.14):
            with self.assertRaisesRegex(
                TypeError, "Invalid URI string type", msg="userinfo=%r" % userinfo
            ):
                uricompose(authority=[userinfo, "", None])  # type: ignore
            with self.assertRaisesRegex(
                TypeError, "Invalid URI string type", msg="userinfo=%r" % userinfo
            ):
                uricompose(userinfo=userinfo)  # type: ignore

    def test_authority_override(self):
        cases = [
            ("//user@example.com:42", None, "user", "example.com", 42),
            ("//user@example.com:42", None, b"user", b"example.com", 42),
            ("//user@example.com:42", "", "user", "example.com", 42),
            ("//user@example.com:42", b"", b"user", b"example.com", 42),
            ("//user@example.com:42", "example.com", "user", None, 42),
            ("//user@example.com:42", "user@:42", None, "example.com", None),
            ("//user@example.com:42", b"", b"user", b"example.com", b"42"),
            ("//user@example.com:42", b"example.com", b"user", None, 42),
            ("//user@example.com:42", b"user@:42", None, b"example.com", None),
            ("//user@example.com:42", b"user@:42", None, "example.com", None),
            ("//user@example.com:42", "user@:42", None, b"example.com", None),
            (
                "//user@example.com:42",
                b"nobody@localhost:80",
                "user",
                b"example.com",
                "42",
            ),
            (
                "//user@example.com:42",
                "nobody@localhost:80",
                b"user",
                "example.com",
                b"42",
            ),
            (
                "//user@example.com:42",
                b"nobody@localhost:80",
                b"user",
                b"example.com",
                b"42",
            ),
        ]
        for uri, authority, userinfo, host, port in cases:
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
        ]
        for uri, path in cases:
            self.check(uri, path=path)
        # invalid path with authority
        for path in ("foo", b"foo"):
            with self.assertRaisesRegex(
                ValueError,
                "Invalid path with authority component",
                msg="path=%r" % path,
            ):
                uricompose(authority="auth", path=path)
        # invalid path without authority
        for path in ("//", b"//", "//foo", b"//foo"):
            with self.assertRaisesRegex(
                ValueError,
                "Invalid path without authority component",
                msg="path=%r" % path,
            ):
                uricompose(path=path)
        # invalid path type
        for path in (None, True, 42, 3.14, ["foo"]):
            with self.assertRaisesRegex(
                TypeError, "Invalid URI string type", msg="path=%r" % path
            ):
                uricompose(path=path)  # type: ignore

    def test_query(self):
        from collections import OrderedDict as od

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
            ("?name=foo&type=bar", od([("name", "foo"), ("type", "bar")])),
            ("?name=foo&type=bar", od([(b"name", b"foo"), (b"type", b"bar")])),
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
        with self.assertRaisesRegex(TypeError, "Invalid query type"):
            uricompose(query=0)  # type: ignore
        # invalid query item
        with self.assertRaises(TypeError):
            uricompose(query=[1])  # type: ignore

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
                for query in ([("x", "foo")], {"x": "foo"}):
                    with self.assertRaisesRegex(exception, message, msg=repr(sep)):
                        uricompose(query=query, querysep=sep)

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
        with self.assertRaises(UnicodeEncodeError):
            uricompose(path="/\u20ac", encoding="latin-1")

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
            ("#a%23b", "a#b"),
            ("#a%23b", b"a#b"),
            ("#%C3%A4", "\xe4"),
            ("#%C3%A4", b"\xc3\xa4"),
        ]
        for uri, fragment in cases:
            self.check(uri, fragment=fragment)
        # invalid fragment type
        for fragment in (True, 42, 3.14, ["nose"]):
            with self.assertRaisesRegex(
                TypeError, "Invalid URI string type", msg="fragment=%r" % fragment
            ):
                uricompose(fragment=fragment)  # type: ignore
