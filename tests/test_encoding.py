import unittest

from uritools import RESERVED, UNRESERVED, uridecode, uriencode


class EncodingTest(unittest.TestCase):
    def check(self, decoded, encoded, safe="", encoding="utf-8"):
        self.assertEqual(uriencode(decoded, safe, encoding), encoded)
        self.assertEqual(uridecode(encoded, encoding), decoded)
        # swap bytes/string types
        self.assertEqual(uriencode(decoded.encode(encoding), safe, encoding), encoded)
        self.assertEqual(uridecode(encoded.decode("ascii"), encoding), decoded)

    def check_error(self, exception, message, func, *args):
        with self.assertRaisesRegex(exception, message, msg="%r%r" % (func, args)):
            func(*args)

    def test_encoding(self):
        cases = [
            ("", b""),
            (" ", b"%20"),
            ("%", b"%25"),
            ("~", b"~"),
            (UNRESERVED, UNRESERVED.encode("ascii")),
        ]
        for decoded, encoded in cases:
            self.check(decoded, encoded)

    def test_safe_encoding(self):
        cases = [
            ("", b"", ""),
            ("", b"", b""),
            (" ", b" ", " "),
            (" ", b" ", b" "),
            ("%", b"%", "%"),
            ("%", b"%", b"%"),
            (RESERVED, RESERVED.encode("ascii"), RESERVED),
        ]
        for decoded, encoded, safe in cases:
            self.check(decoded, encoded, safe)

    def test_utf8_encoding(self):
        cases = [("\xf6lk\xfcrbis", b"%C3%B6lk%C3%BCrbis")]
        for decoded, encoded in cases:
            self.check(decoded, encoded, encoding="utf-8")

    def test_latin1_encoding(self):
        cases = [("\xf6lk\xfcrbis", b"%F6lk%FCrbis")]
        for decoded, encoded in cases:
            self.check(decoded, encoded, encoding="latin-1")

    def test_idna_encoding(self):
        cases = [("\xf6lk\xfcrbis", b"xn--lkrbis-vxa4c")]
        for decoded, encoded in cases:
            self.check(decoded, encoded, encoding="idna")

    def test_defaults(self):
        cases = [
            (" ", b"%20"),
            ("\xf6lk\xfcrbis", b"%C3%B6lk%C3%BCrbis"),
        ]
        for decoded, encoded in cases:
            self.assertEqual(uriencode(decoded), encoded)
            self.assertEqual(uridecode(encoded), decoded)
            # swap bytes/string types
            self.assertEqual(uriencode(decoded.encode()), encoded)
            self.assertEqual(uridecode(encoded.decode()), decoded)

    def test_decode_bytes(self):
        cases = [
            ("%F6lk%FCrbis", b"\xf6lk\xfcrbis"),
            (b"%F6lk%FCrbis", b"\xf6lk\xfcrbis"),
        ]
        for uristring, expected in cases:
            self.assertEqual(uridecode(uristring, encoding=None), expected)

    def test_encode_bytes(self):
        cases = [(b"\xf6lk\xfcrbis", b"%F6lk%FCrbis")]
        for uristring, expected in cases:
            self.assertEqual(uriencode(uristring, encoding=None), expected)

    def test_decode_invalid(self):
        cases = [
            ("%", "%"),
            ("%zz", "%zz"),
            ("a%1", "a%1"),
            ("%zzrest", "%zzrest"),
            ("%%41", "%A"),
            ("%4%41", "%4A"),
        ]
        for uristring, expected in cases:
            self.assertEqual(uridecode(uristring), expected)
            self.assertEqual(uridecode(uristring.encode()), expected)

    def test_decode_errors(self):
        cases = [
            (UnicodeError, b"%FF", "utf-8"),
        ]
        for exception, string, encoding in cases:
            self.check_error(exception, "", uridecode, string, encoding)

    def test_encode_errors(self):
        cases = [
            (UnicodeError, "\xff", b"", "ascii"),
        ]
        for exception, string, safe, encoding in cases:
            self.check_error(exception, "", uriencode, string, safe, encoding)

    def test_decode_type_errors(self):
        for uristring in (None, True, 42, 3.14, ["foo"], bytearray(b"foo")):
            self.check_error(TypeError, "Invalid URI string type", uridecode, uristring)

    def test_encode_type_errors(self):
        for uristring in (None, True, 42, 3.14, ["foo"], bytearray(b"foo")):
            self.check_error(TypeError, "Invalid URI string type", uriencode, uristring)
