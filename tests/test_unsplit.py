import unittest

from uritools import uriunsplit


class UnsplitTest(unittest.TestCase):
    def check(self, split, uri):
        result = uriunsplit(split)
        self.assertEqual(result, uri)

    def check_error(self, exception, message, func, *args):
        with self.assertRaisesRegex(exception, message, msg="%r%r" % (func, args)):
            func(*args)

    def test_rfc3986_3(self):
        """uriunsplit test cases from [RFC3986] 3. Syntax Components"""
        cases = [
            (
                ("foo", "example.com:8042", "/over/there", "name=ferret", "nose"),
                "foo://example.com:8042/over/there?name=ferret#nose",
            ),
            (
                ("urn", None, "example:animal:ferret:nose", None, None),
                "urn:example:animal:ferret:nose",
            ),
            (
                (b"foo", b"example.com:8042", b"/over/there", b"name=ferret", b"nose"),
                b"foo://example.com:8042/over/there?name=ferret#nose",
            ),
            (
                (b"urn", None, b"example:animal:ferret:nose", None, None),
                b"urn:example:animal:ferret:nose",
            ),
        ]
        for parts, uri in cases:
            self.check(parts, uri)

    def test_mixed_types(self):
        # the type of `path` selects the result type; all other parts must match
        cases = [
            ("foo", None, b"/over/there", None, None),
            (b"foo", None, "/over/there", None, None),
            (None, "example.com", b"/over/there", None, None),
            (None, b"example.com", "/over/there", None, None),
            (None, None, "/over/there", None, b"nose"),
            (None, None, "/over/there", b"name=ferret", None),
        ]
        for parts in cases:
            self.check_error(TypeError, "", uriunsplit, parts)
