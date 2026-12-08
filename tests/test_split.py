import ipaddress
import unittest

from uritools import urisplit


class SplitTest(unittest.TestCase):
    def check(self, uri, parts):
        result = urisplit(uri)
        self.assertEqual(result, parts, "Error parsing %r" % uri)
        self.assertEqual(result.geturi(), uri, "Error recomposing %r" % uri)

    def check_error(self, exception, message, func, *args):
        with self.assertRaisesRegex(exception, message, msg="%r%r" % (func, args)):
            func(*args)

    def test_rfc3986(self):
        """urisplit test cases from [RFC3986] 3. Syntax Components"""
        cases = [
            (
                "foo://example.com:8042/over/there?name=ferret#nose",
                ("foo", "example.com:8042", "/over/there", "name=ferret", "nose"),
            ),
            (
                "urn:example:animal:ferret:nose",
                ("urn", None, "example:animal:ferret:nose", None, None),
            ),
            (
                b"foo://example.com:8042/over/there?name=ferret#nose",
                (b"foo", b"example.com:8042", b"/over/there", b"name=ferret", b"nose"),
            ),
            (
                b"urn:example:animal:ferret:nose",
                (b"urn", None, b"example:animal:ferret:nose", None, None),
            ),
        ]
        for uri, parts in cases:
            self.check(uri, parts)

    def test_abnormal(self):
        cases = [
            ("", (None, None, "", None, None)),
            (":", (None, None, ":", None, None)),
            (":/", (None, None, ":/", None, None)),
            ("://", (None, None, "://", None, None)),
            ("://?", (None, None, "://", "", None)),
            ("://#", (None, None, "://", None, "")),
            ("://?#", (None, None, "://", "", "")),
            ("//", (None, "", "", None, None)),
            ("//:", (None, ":", "", None, None)),
            ("///", (None, "", "/", None, None)),
            ("//?", (None, "", "", "", None)),
            ("//#", (None, "", "", None, "")),
            ("//?#", (None, "", "", "", "")),
            ("#foo\nbar", (None, None, "", None, "foo\nbar")),
            ("?foo\nbar#baz\n", (None, None, "", "foo\nbar", "baz\n")),
            ("?", (None, None, "", "", None)),
            ("??", (None, None, "", "?", None)),
            ("?#", (None, None, "", "", "")),
            ("#", (None, None, "", None, "")),
            ("##", (None, None, "", None, "#")),
            ("?:", (None, None, "", ":", None)),
            ("#:", (None, None, "", None, ":")),
            ("_:", (None, None, "_:", None, None)),
            (b"", (None, None, b"", None, None)),
            (b":", (None, None, b":", None, None)),
            (b":/", (None, None, b":/", None, None)),
            (b"://", (None, None, b"://", None, None)),
            (b"://?", (None, None, b"://", b"", None)),
            (b"://#", (None, None, b"://", None, b"")),
            (b"://?#", (None, None, b"://", b"", b"")),
            (b"//", (None, b"", b"", None, None)),
            (b"//:", (None, b":", b"", None, None)),
            (b"///", (None, b"", b"/", None, None)),
            (b"//?", (None, b"", b"", b"", None)),
            (b"//#", (None, b"", b"", None, b"")),
            (b"//?#", (None, b"", b"", b"", b"")),
            (b"?", (None, None, b"", b"", None)),
            (b"??", (None, None, b"", b"?", None)),
            (b"?#", (None, None, b"", b"", b"")),
            (b"#", (None, None, b"", None, b"")),
            (b"##", (None, None, b"", None, b"#")),
            (b"?:", (None, None, b"", b":", None)),
            (b"#:", (None, None, b"", None, b":")),
            (b"_:", (None, None, b"_:", None, None)),
            (b"#foo\nbar", (None, None, b"", None, b"foo\nbar")),
            (b"?foo\nbar#baz\n", (None, None, b"", b"foo\nbar", b"baz\n")),
        ]
        for uri, parts in cases:
            self.check(uri, parts)

    def test_members(self):
        uri = "foo://user@example.com:8042/over/there?name=ferret#nose"
        result = urisplit(uri)
        self.assertEqual(result.scheme, "foo")
        self.assertEqual(result.authority, "user@example.com:8042")
        self.assertEqual(result.path, "/over/there")
        self.assertEqual(result.query, "name=ferret")
        self.assertEqual(result.fragment, "nose")
        self.assertEqual(result.userinfo, "user")
        self.assertEqual(result.host, "example.com")
        self.assertEqual(result.port, "8042")
        self.assertEqual(result.geturi(), uri)
        self.assertEqual(result.getscheme(), "foo")
        self.assertEqual(result.getauthority(), ("user", "example.com", 8042))
        self.assertEqual(result.getuserinfo(), "user")
        self.assertEqual(result.gethost(), "example.com")
        self.assertEqual(result.getport(), 8042)
        self.assertEqual(result.getpath(), "/over/there")
        self.assertEqual(result.getquery(), "name=ferret")
        self.assertEqual(dict(result.getquerydict()), {"name": ["ferret"]})
        self.assertEqual(list(result.getquerylist()), [("name", "ferret")])
        self.assertEqual(result.getfragment(), "nose")

        uri = "urn:example:animal:ferret:nose"
        result = urisplit(uri)
        self.assertEqual(result.scheme, "urn")
        self.assertEqual(result.authority, None)
        self.assertEqual(result.path, "example:animal:ferret:nose")
        self.assertEqual(result.query, None)
        self.assertEqual(result.fragment, None)
        self.assertEqual(result.userinfo, None)
        self.assertEqual(result.host, None)
        self.assertEqual(result.port, None)
        self.assertEqual(result.geturi(), uri)
        self.assertEqual(result.getscheme(), "urn")
        self.assertEqual(result.getauthority(), (None, None, None))
        self.assertEqual(result.getuserinfo(), None)
        self.assertEqual(result.gethost(), None)
        self.assertEqual(result.getport(), None)
        self.assertEqual(result.getpath(), "example:animal:ferret:nose")
        self.assertEqual(result.getquery(), None)
        self.assertEqual(dict(result.getquerydict()), {})
        self.assertEqual(list(result.getquerylist()), [])
        self.assertEqual(result.getfragment(), None)

        uri = "file:///"
        result = urisplit(uri)
        self.assertEqual(result.scheme, "file")
        self.assertEqual(result.authority, "")
        self.assertEqual(result.path, "/")
        self.assertEqual(result.query, None)
        self.assertEqual(result.fragment, None)
        self.assertEqual(result.userinfo, None)
        self.assertEqual(result.host, "")
        self.assertEqual(result.port, None)
        self.assertEqual(result.geturi(), uri)
        self.assertEqual(result.getscheme(), "file")
        self.assertEqual(result.getauthority(), (None, "", None))
        self.assertEqual(result.getuserinfo(), None)
        self.assertEqual(result.gethost(), "")
        self.assertEqual(result.getport(), None)
        self.assertEqual(result.getpath(), "/")
        self.assertEqual(result.getquery(), None)
        self.assertEqual(dict(result.getquerydict()), {})
        self.assertEqual(list(result.getquerylist()), [])
        self.assertEqual(result.getfragment(), None)

        uri = b"foo://user@example.com:8042/over/there?name=ferret#nose"
        result = urisplit(uri)
        self.assertEqual(result.scheme, b"foo")
        self.assertEqual(result.authority, b"user@example.com:8042")
        self.assertEqual(result.path, b"/over/there")
        self.assertEqual(result.query, b"name=ferret")
        self.assertEqual(result.fragment, b"nose")
        self.assertEqual(result.userinfo, b"user")
        self.assertEqual(result.host, b"example.com")
        self.assertEqual(result.port, b"8042")
        self.assertEqual(result.geturi(), uri)
        self.assertEqual(result.getscheme(), "foo")
        self.assertEqual(result.getauthority(), ("user", "example.com", 8042))
        self.assertEqual(result.getuserinfo(), "user")
        self.assertEqual(result.gethost(), "example.com")
        self.assertEqual(result.getport(), 8042)
        self.assertEqual(result.getpath(), "/over/there")
        self.assertEqual(result.getquery(), "name=ferret")
        self.assertEqual(dict(result.getquerydict()), {"name": ["ferret"]})
        self.assertEqual(list(result.getquerylist()), [("name", "ferret")])
        self.assertEqual(result.getfragment(), "nose")

        uri = b"urn:example:animal:ferret:nose"
        result = urisplit(uri)
        self.assertEqual(result.scheme, b"urn")
        self.assertEqual(result.authority, None)
        self.assertEqual(result.path, b"example:animal:ferret:nose")
        self.assertEqual(result.query, None)
        self.assertEqual(result.fragment, None)
        self.assertEqual(result.userinfo, None)
        self.assertEqual(result.host, None)
        self.assertEqual(result.port, None)
        self.assertEqual(result.geturi(), uri)
        self.assertEqual(result.getscheme(), "urn")
        self.assertEqual(result.getauthority(), (None, None, None))
        self.assertEqual(result.getuserinfo(), None)
        self.assertEqual(result.gethost(), None)
        self.assertEqual(result.getport(), None)
        self.assertEqual(result.getpath(), "example:animal:ferret:nose")
        self.assertEqual(result.getquery(), None)
        self.assertEqual(dict(result.getquerydict()), {})
        self.assertEqual(list(result.getquerylist()), [])
        self.assertEqual(result.getfragment(), None)

        uri = b"file:///"
        result = urisplit(uri)
        self.assertEqual(result.scheme, b"file")
        self.assertEqual(result.authority, b"")
        self.assertEqual(result.path, b"/")
        self.assertEqual(result.query, None)
        self.assertEqual(result.fragment, None)
        self.assertEqual(result.userinfo, None)
        self.assertEqual(result.host, b"")
        self.assertEqual(result.port, None)
        self.assertEqual(result.geturi(), uri)
        self.assertEqual(result.getscheme(), "file")
        self.assertEqual(result.getauthority(), (None, "", None))
        self.assertEqual(result.getuserinfo(), None)
        self.assertEqual(result.gethost(), "")
        self.assertEqual(result.getport(), None)
        self.assertEqual(result.getpath(), "/")
        self.assertEqual(result.getquery(), None)
        self.assertEqual(dict(result.getquerydict()), {})
        self.assertEqual(list(result.getquerylist()), [])
        self.assertEqual(result.getfragment(), None)

    def test_getscheme(self):
        self.assertEqual(urisplit("foo").getscheme(default="bar"), "bar")
        self.assertEqual(urisplit("foo:").getscheme(default="bar"), "foo")
        self.assertEqual(urisplit("FOO:").getscheme(default="bar"), "foo")
        self.assertEqual(urisplit("FOO_BAR:/").getscheme(default="x"), "x")
        self.assertEqual(urisplit(b"foo").getscheme(default="bar"), "bar")
        self.assertEqual(urisplit(b"foo:").getscheme(default="bar"), "foo")
        self.assertEqual(urisplit(b"FOO:").getscheme(default="bar"), "foo")
        self.assertEqual(urisplit(b"FOO_BAR:/").getscheme(default="x"), "x")

    def test_getauthority(self):
        from ipaddress import IPv4Address, IPv6Address

        cases = [
            ("urn:example:animal:ferret:nose", None, (None, None, None)),
            ("file:///", None, (None, "", None)),
            (
                "http://userinfo@Test.python.org:5432/foo/",
                None,
                ("userinfo", "test.python.org", 5432),
            ),
            (
                "http://userinfo@12.34.56.78:5432/foo/",
                None,
                ("userinfo", IPv4Address("12.34.56.78"), 5432),
            ),
            (
                "http://userinfo@[::1]:5432/foo/",
                None,
                ("userinfo", IPv6Address("::1"), 5432),
            ),
            (
                "http://@host/",
                None,
                ("", "host", None),
            ),
            (
                "http://user@domain@host:80/",
                None,
                ("user@domain", "host", 80),
            ),
            (
                "urn:example:animal:ferret:nose",
                ("nobody", "localhost", 42),
                ("nobody", "localhost", 42),
            ),
            ("file:///", ("nobody", "localhost", 42), ("nobody", "localhost", 42)),
            (
                "http://Test.python.org/foo/",
                ("nobody", "localhost", 42),
                ("nobody", "test.python.org", 42),
            ),
            (
                "http://userinfo@Test.python.org/foo/",
                ("nobody", "localhost", 42),
                ("userinfo", "test.python.org", 42),
            ),
            (
                "http://Test.python.org:5432/foo/",
                ("nobody", "localhost", 42),
                ("nobody", "test.python.org", 5432),
            ),
            (
                "http://userinfo@Test.python.org:5432/foo/",
                ("nobody", "localhost", 42),
                ("userinfo", "test.python.org", 5432),
            ),
            (
                "urn:example:animal:ferret:nose",
                (b"nobody", b"localhost", 42),
                (b"nobody", b"localhost", 42),
            ),
            ("file:///", (b"nobody", b"localhost", 42), (b"nobody", b"localhost", 42)),
            (
                "http://Test.python.org/foo/",
                (b"nobody", b"localhost", 42),
                (b"nobody", "test.python.org", 42),
            ),
            (
                "http://@Test.python.org:5432/foo/",
                (b"nobody", b"localhost", 42),
                ("", "test.python.org", 5432),
            ),
            (
                "http://userinfo@Test.python.org:5432/foo/",
                (b"nobody", b"localhost", 42),
                ("userinfo", "test.python.org", 5432),
            ),
        ]
        for uri, default, authority in cases:
            self.assertEqual(urisplit(uri).getauthority(default), authority)
            self.assertEqual(urisplit(uri.encode()).getauthority(default), authority)
        for uri in ["http://[::1/", "http://::1]/"]:
            for parts in (urisplit(uri), urisplit(uri.encode())):
                self.check_error(ValueError, "mismatched brackets", parts.getauthority)
        for parts, default in [
            (urisplit(""), ("userinfo", "test.python.org")),
            (urisplit(b""), (b"userinfo", b"test.python.org")),
        ]:
            self.check_error(TypeError, "Invalid default type", parts.getauthority, 42)
            self.check_error(
                ValueError, "Invalid default length", parts.getauthority, default
            )

    def test_gethost(self):
        from ipaddress import IPv4Address, IPv6Address

        cases = [
            ("http://Test.python.org:5432/foo/", "test.python.org"),
            ("http://12.34.56.78:5432/foo/", IPv4Address("12.34.56.78")),
            ("http://[::1]:5432/foo/", IPv6Address("::1")),
        ]
        for uri, host in cases:
            self.assertEqual(urisplit(uri).gethost(), host)
            self.assertEqual(urisplit(uri.encode()).gethost(), host)
        for uri in ["http://[::1/", "http://::1]/"]:
            for parts in (urisplit(uri), urisplit(uri.encode())):
                self.check_error(ValueError, "mismatched brackets", parts.gethost)

    def test_getport(self):
        for uri in ["foo://bar", "foo://bar:", "foo://bar/", "foo://bar:/"]:
            result = urisplit(uri)
            assert result.authority is not None
            if result.authority.endswith(":"):
                self.assertEqual(result.port, "")
            else:
                self.assertEqual(result.port, None)
            self.assertEqual(result.gethost(), "bar")
            self.assertEqual(result.getport(8000), 8000)
            result = urisplit(uri.encode())
            assert result.authority is not None
            if result.authority.endswith(b":"):
                self.assertEqual(result.port, b"")
            else:
                self.assertEqual(result.port, None)
            self.assertEqual(result.gethost(), "bar")
            self.assertEqual(result.getport(8000), 8000)

    def test_getpath(self):
        cases = [
            ("", "", "/"),
            (".", "./", "/"),
            ("./", "./", "/"),
            ("./.", "./", "/"),
            ("./..", "../", "/"),
            ("./foo", "foo", "/foo"),
            ("./foo/", "foo/", "/foo/"),
            ("./foo/.", "foo/", "/foo/"),
            ("./foo/..", "./", "/"),
            ("..", "../", "/"),
            ("../", "../", "/"),
            ("../.", "../", "/"),
            ("../..", "../../", "/"),
            ("../foo", "../foo", "/foo"),
            ("../foo/", "../foo/", "/foo/"),
            ("../foo/.", "../foo/", "/foo/"),
            ("../foo/..", "../", "/"),
            ("../../foo", "../../foo", "/foo"),
            ("../../foo/", "../../foo/", "/foo/"),
            ("../../foo/.", "../../foo/", "/foo/"),
            ("../../foo/..", "../../", "/"),
            ("../../foo/../bar", "../../bar", "/bar"),
            ("../../foo/../bar/", "../../bar/", "/bar/"),
            ("../../foo/../bar/.", "../../bar/", "/bar/"),
            ("../../foo/../bar/..", "../../", "/"),
            ("../../foo/../..", "../../../", "/"),
            ("%2e%2E/foo", "../foo", "/foo"),
            ("foo/%2E%2E/bar", "bar", "/bar"),
            ("foo/%252E%252E/bar", "foo/%2E%2E/bar", "/foo/%2E%2E/bar"),
            ("foo%2Fbar/../baz", "baz", "/baz"),
            ("foo/..%2F..%2Fbar", "../bar", "/bar"),
        ]
        for uri, relpath, abspath in cases:
            parts = urisplit(uri)
            self.assertEqual(relpath, parts.getpath())
            parts = urisplit(uri.encode("ascii"))
            self.assertEqual(relpath, parts.getpath())
            parts = urisplit("/" + uri)
            self.assertEqual(abspath, parts.getpath())
            self.assertEqual(abspath.encode("ascii"), parts.getpath(encoding=None))
            parts = urisplit(("/" + uri).encode("ascii"))
            self.assertEqual(abspath, parts.getpath())
            self.assertEqual(abspath.encode("ascii"), parts.getpath(encoding=None))

    def test_getquery(self):
        cases = [
            ("", [], {}),
            ("?", [], {}),
            ("?&", [], {}),
            ("?&&", [], {}),
            ("?=", [("", "")], {"": [""]}),
            ("?=a", [("", "a")], {"": ["a"]}),
            ("?a", [("a", None)], {"a": [None]}),
            ("?a=", [("a", "")], {"a": [""]}),
            ("?&a=b", [("a", "b")], {"a": ["b"]}),
            (
                "?a=a+b&b=b+c",
                [("a", "a+b"), ("b", "b+c")],
                {"a": ["a+b"], "b": ["b+c"]},
            ),
            (
                "?a=a%20b&b=b%20c",
                [("a", "a b"), ("b", "b c")],
                {"a": ["a b"], "b": ["b c"]},
            ),
            ("?a=1&a=2", [("a", "1"), ("a", "2")], {"a": ["1", "2"]}),
        ]
        for query, querylist, querydict in cases:
            for parts in (urisplit(query), urisplit(query.encode())):
                self.assertEqual(
                    parts.getquerylist(),
                    querylist,
                    "Error parsing query list for %r" % query,
                )
                self.assertEqual(
                    parts.getquerydict(),
                    querydict,
                    "Error parsing query dict for %r" % query,
                )
        self.assertEqual(urisplit("foo").getquery(default="bar"), "bar")
        self.assertEqual(urisplit("foo?").getquery(default="bar"), "")
        self.assertEqual(urisplit(b"foo").getquery(default="bar"), "bar")
        self.assertEqual(urisplit(b"foo?").getquery(default="bar"), "")

    def test_getquerysep(self):
        cases = [
            ("&", "?a=b", [("a", "b")]),
            (b"&", b"?a=b", [("a", "b")]),
            (";", "?a=b", [("a", "b")]),
            (b";", b"?a=b", [("a", "b")]),
            ("&", "?a=a+b&b=b+c", [("a", "a+b"), ("b", "b+c")]),
            (b"&", b"?a=a+b&b=b+c", [("a", "a+b"), ("b", "b+c")]),
            (";", "?a=a+b;b=b+c", [("a", "a+b"), ("b", "b+c")]),
            (b";", b"?a=a+b;b=b+c", [("a", "a+b"), ("b", "b+c")]),
            ("&", "?a=a+b;b=b+c", [("a", "a+b;b=b+c")]),
            (b"&", b"?a=a+b;b=b+c", [("a", "a+b;b=b+c")]),
            (";", "?a=a+b&b=b+c", [("a", "a+b&b=b+c")]),
            (b";", b"?a=a+b&b=b+c", [("a", "a+b&b=b+c")]),
            ("&", "?a&b", [("a", None), ("b", None)]),
            (b"&", b"?a&b", [("a", None), ("b", None)]),
            (";", "?a;b", [("a", None), ("b", None)]),
            (b";", b"?a;b", [("a", None), ("b", None)]),
            (b"&", "?a&b", [("a", None), ("b", None)]),
            ("&", b"?a&b", [("a", None), ("b", None)]),
        ]
        for sep, query, querylist in cases:
            parts = urisplit(query)
            self.assertEqual(
                parts.getquerylist(sep),
                querylist,
                "Error parsing query list for %r" % query,
            )
        for sep in (None, True, 42, 3.14, ["&"], bytearray(b"&")):
            for parts in (urisplit("?a=b"), urisplit(b"?a=b")):
                for method in (parts.getquerylist, parts.getquerydict):
                    self.check_error(TypeError, "Invalid separator type", method, sep)

    def test_getfragment(self):
        self.assertEqual(urisplit("foo").getfragment(default="bar"), "bar")
        self.assertEqual(urisplit("foo#").getfragment(default="bar"), "")
        self.assertEqual(urisplit(b"foo").getfragment(default="bar"), "bar")
        self.assertEqual(urisplit(b"foo#").getfragment(default="bar"), "")

    def test_transform(self):
        cases = [
            ("../g?y#s", {}, "http://a/b/g?y#s"),
            ("http:g", {}, "http://a/b/c/g"),
            ("http:g", {"strict": True}, "http:g"),
        ]
        for ref, kwargs, uri in cases:
            parts = urisplit("http://a/b/c/d;p?q").transform(ref, **kwargs)
            self.assertEqual(parts, urisplit(uri))
            parts = urisplit(b"http://a/b/c/d;p?q").transform(ref.encode(), **kwargs)
            self.assertEqual(parts, urisplit(uri.encode()))

    def test_ipv4_literal(self):
        cases = [
            ("http://12.34.56.78/foo/", "12.34.56.78", None),
            ("http://12.34.56.78:/foo/", "12.34.56.78", None),
            ("http://12.34.56.78:5432/foo/", "12.34.56.78", 5432),
            ("http://1.2.3.4:6789/foo/", "1.2.3.4", 6789),
        ]
        for uri, host, port in cases:
            for parts in (urisplit(uri), urisplit(uri.encode("ascii"))):
                self.assertEqual(host, str(parts.gethost()))
                self.assertEqual(port, parts.getport())

    def test_ipv6_literal(self):
        cases = [
            ("http://[::1]:5432/foo/", "0000:0000:0000:0000:0000:0000:0000:0001", 5432),
            (
                "http://[dead:beef::1]:5432/foo/",
                "dead:beef:0000:0000:0000:0000:0000:0001",
                5432,
            ),
            (
                "http://[dead:beef::]:5432/foo/",
                "dead:beef:0000:0000:0000:0000:0000:0000",
                5432,
            ),
            (
                "http://[dead:beef:cafe:5417:affe:8FA3:deaf:feed]:5432/foo/",
                "dead:beef:cafe:5417:affe:8fa3:deaf:feed",
                5432,
            ),
            ("http://[::1]/foo/", "0000:0000:0000:0000:0000:0000:0000:0001", None),
            (
                "http://[dead:beef::1]/foo/",
                "dead:beef:0000:0000:0000:0000:0000:0001",
                None,
            ),
            (
                "http://[dead:beef::]/foo/",
                "dead:beef:0000:0000:0000:0000:0000:0000",
                None,
            ),
            (
                "http://[dead:beef:cafe:5417:affe:8FA3:deaf:feed]/foo/",
                "dead:beef:cafe:5417:affe:8fa3:deaf:feed",
                None,
            ),
            ("http://[::1]:/foo/", "0000:0000:0000:0000:0000:0000:0000:0001", None),
            (
                "http://[dead:beef::1]:/foo/",
                "dead:beef:0000:0000:0000:0000:0000:0001",
                None,
            ),
            (
                "http://[dead:beef::]:/foo/",
                "dead:beef:0000:0000:0000:0000:0000:0000",
                None,
            ),
            (
                "http://[dead:beef:cafe:5417:affe:8FA3:deaf:feed]:/foo/",
                "dead:beef:cafe:5417:affe:8fa3:deaf:feed",
                None,
            ),
        ]
        for uri, host, port in cases:
            for parts in (urisplit(uri), urisplit(uri.encode("ascii"))):
                result = parts.gethost()
                assert isinstance(result, ipaddress.IPv6Address)
                self.assertEqual(host, result.exploded)
                self.assertEqual(port, parts.getport())

    def test_ipv4_mapped_literal(self):
        # Since Python 3.13, the "alternative form" is used for
        # IPv4-mapped addresses, see RFC 4291 2.2 p.3.
        cases = [
            (
                "http://[::12.34.56.78]:5432/foo/",
                [
                    "0000:0000:0000:0000:0000:0000:0c22:384e",
                    "0000:0000:0000:0000:0000:0000:12.34.56.78",
                ],
                5432,
            ),
            (
                "http://[::ffff:12.34.56.78]:5432/foo/",
                [
                    "0000:0000:0000:0000:0000:ffff:0c22:384e",
                    "0000:0000:0000:0000:0000:ffff:12.34.56.78",
                ],
                5432,
            ),
            (
                "http://[::12.34.56.78]/foo/",
                [
                    "0000:0000:0000:0000:0000:0000:0c22:384e",
                    "0000:0000:0000:0000:0000:0000:12.34.56.78",
                ],
                None,
            ),
            (
                "http://[::ffff:12.34.56.78]/foo/",
                [
                    "0000:0000:0000:0000:0000:ffff:0c22:384e",
                    "0000:0000:0000:0000:0000:ffff:12.34.56.78",
                ],
                None,
            ),
            (
                "http://[::12.34.56.78]:/foo/",
                [
                    "0000:0000:0000:0000:0000:0000:0c22:384e",
                    "0000:0000:0000:0000:0000:0000:12.34.56.78",
                ],
                None,
            ),
            (
                "http://[::ffff:12.34.56.78]:/foo/",
                [
                    "0000:0000:0000:0000:0000:ffff:0c22:384e",
                    "0000:0000:0000:0000:0000:ffff:12.34.56.78",
                ],
                None,
            ),
        ]
        for uri, hosts, port in cases:
            parts = urisplit(uri)
            result = parts.gethost()
            assert isinstance(result, ipaddress.IPv6Address)
            self.assertIn(result.exploded, hosts)
            self.assertEqual(parts.getport(), port)
            parts = urisplit(uri.encode("ascii"))
            result = parts.gethost()
            assert isinstance(result, ipaddress.IPv6Address)
            self.assertIn(result.exploded, hosts)
            self.assertEqual(parts.getport(), port)

    def test_invalid_ip_literal(self):
        uris = [
            "http://::12.34.56.78]/",
            "http://[::1/foo/",
            "ftp://[::1/foo/bad]/bad",
            "http://[::1/foo/bad]/bad",
            "http://[foo]/",
            "http://[v7.future]",
        ]
        for uri in uris:
            for parts in (urisplit(uri), urisplit(uri.encode("ascii"))):
                self.check_error(ValueError, "", parts.gethost)
        # RFC 3986 3.2.2: the IPvFuture version flag is case-insensitive
        for uri in ["http://[v7.future]/", "http://[V7.future]/"]:
            for parts in (urisplit(uri), urisplit(uri.encode("ascii"))):
                self.check_error(ValueError, "mechanism not supported", parts.gethost)
        # RFC 3986 3.2.2: an IPv6address has no zone identifier
        for uri in ["http://[fe80::1%eth0]/", "http://[fe80::1%25eth0]/"]:
            for parts in (urisplit(uri), urisplit(uri.encode("ascii"))):
                self.check_error(
                    ValueError, "Zone identifier not supported", parts.gethost
                )

    def test_encoding_none(self):
        uri = "foo://user@example.com:8042/over/there?name=ferret#nose"
        for ref in [uri, uri.encode("ascii")]:
            parts = urisplit(ref)
            self.assertEqual(
                parts.getauthority(encoding=None),
                (b"user", "example.com", 8042),
            )
            self.assertEqual(parts.getuserinfo(encoding=None), b"user")
            self.assertEqual(parts.getpath(encoding=None), b"/over/there")
            self.assertEqual(parts.getquery(encoding=None), b"name=ferret")
            self.assertEqual(parts.getfragment(encoding=None), b"nose")
            self.assertEqual(parts.getquerylist(encoding=None), [(b"name", b"ferret")])
            self.assertEqual(
                dict(parts.getquerydict(encoding=None)), {b"name": [b"ferret"]}
            )

    def test_encoding_none_percent(self):
        uri = "foo:///foo%20bar?name=foo%20bar#foo%20bar"
        for ref in [uri, uri.encode("ascii")]:
            parts = urisplit(ref)
            self.assertEqual(parts.getpath(encoding=None), b"/foo bar")
            self.assertEqual(parts.getquery(encoding=None), b"name=foo bar")
            self.assertEqual(parts.getfragment(encoding=None), b"foo bar")
            self.assertEqual(parts.getquerylist(encoding=None), [(b"name", b"foo bar")])

    def test_encoding_none_defaults(self):
        for parts in (urisplit(""), urisplit(b"")):
            self.assertEqual(parts.getuserinfo(encoding=None), None)
            self.assertEqual(parts.getquery(encoding=None), None)
            self.assertEqual(parts.getfragment(encoding=None), None)
            self.assertEqual(parts.getpath(encoding=None), b"")
            self.assertEqual(parts.getquerylist(encoding=None), [])
            self.assertEqual(dict(parts.getquerydict(encoding=None)), {})

    def test_host_numeric(self):
        # RFC 3986 3.2.2: a registered name may consist of digits only
        cases = [
            ("//12345", "12345", None),
            ("//user@12345", "12345", None),
            ("//12345/path?query#fragment", "12345", None),
            ("//12345:", "12345", ""),
            ("//12345:80", "12345", "80"),
            ("//user@12345:80", "12345", "80"),
        ]
        for uri, host, port in cases:
            result = urisplit(uri)
            self.assertEqual(result.host, host)
            self.assertEqual(result.port, port)
            self.assertEqual(result.gethost(), host)
            self.assertEqual(result.getport(), int(port) if port else None)
            result = urisplit(uri.encode())
            self.assertEqual(result.host, host.encode())
            self.assertEqual(result.port, port.encode() if port is not None else None)
            self.assertEqual(result.gethost(), host)
            self.assertEqual(result.getport(), int(port) if port else None)
