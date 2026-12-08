"""RFC 3986 compliant, scheme-agnostic replacement for `urllib.parse`.

This module defines RFC 3986 compliant replacements for the most
commonly used functions of the Python Standard Library
:mod:`urllib.parse` module.

"""

import collections
import collections.abc
import functools
import ipaddress
import numbers
import re
from string import hexdigits

__all__ = (
    "GEN_DELIMS",
    "RESERVED",
    "SUB_DELIMS",
    "UNRESERVED",
    "isabspath",
    "isabsuri",
    "isnetpath",
    "isrelpath",
    "issamedoc",
    "isuri",
    "uricompose",
    "uridecode",
    "uridefrag",
    "uriencode",
    "urijoin",
    "urisplit",
    "uriunsplit",
)

__version__ = "7.0.2"


# RFC 3986 2.2.  Reserved Characters
#
#   reserved    = gen-delims / sub-delims
#
#   gen-delims  = ":" / "/" / "?" / "#" / "[" / "]" / "@"
#
#   sub-delims  = "!" / "$" / "&" / "'" / "(" / ")"
#               / "*" / "+" / "," / ";" / "="
#
GEN_DELIMS = ":/?#[]@"
SUB_DELIMS = "!$&'()*+,;="
RESERVED = GEN_DELIMS + SUB_DELIMS

# RFC 3986 2.3.  Unreserved Characters
#
#   unreserved  = ALPHA / DIGIT / "-" / "." / "_" / "~"
#
UNRESERVED = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~"

_unreserved = frozenset(UNRESERVED.encode())

# RFC 3986 2.1: For consistency, URI producers and normalizers should
# use uppercase hexadecimal digits for all percent-encodings.
_encoded = [
    bytes([i]) if i in _unreserved else ("%%%02X" % i).encode() for i in range(256)
]

_decoded = {
    (a + b).encode(): bytes.fromhex(a + b) for a in hexdigits for b in hexdigits
}


@functools.lru_cache
def _get_encoded(safe):
    # one lookup table per "safe" value; cache is bounded and thread-safe
    table = _encoded[:]
    for i in safe:
        table[i] = bytes([i])
    return table


def uriencode(uristring, safe="", encoding="utf-8", errors="strict"):
    """Encode a URI string or string component."""
    if isinstance(uristring, str):
        uristring = uristring.encode(encoding, errors)
    elif not isinstance(uristring, bytes):
        raise TypeError("Invalid URI string type: %r" % type(uristring))
    if isinstance(safe, str):
        safe = safe.encode("ascii")
    return b"".join(map(_get_encoded(safe).__getitem__, uristring))


def uridecode(uristring, encoding="utf-8", errors="strict"):
    """Decode a URI string or string component."""
    if isinstance(uristring, str):
        uristring = uristring.encode(encoding or "ascii", errors)
    elif not isinstance(uristring, bytes):
        raise TypeError("Invalid URI string type: %r" % type(uristring))
    parts = uristring.split(b"%")
    result = [parts[0]]
    append = result.append
    decode = _decoded.get
    for s in parts[1:]:
        append(decode(s[:2], b"%" + s[:2]))
        append(s[2:])
    if encoding is not None:
        return b"".join(result).decode(encoding, errors)
    else:
        return b"".join(result)


class DefragResult(collections.namedtuple("DefragResult", "uri fragment")):
    """Class to hold :func:`uridefrag` results."""

    __slots__ = ()  # prevent creation of instance dictionary

    def geturi(self):
        """Return the recombined version of the original URI as a string."""
        fragment = self.fragment
        if fragment is None:
            return self.uri
        elif isinstance(fragment, bytes):
            return self.uri + b"#" + fragment
        else:
            return self.uri + "#" + fragment

    def getfragment(self, default=None, encoding="utf-8", errors="strict"):
        """Return the decoded fragment identifier, or `default` if the
        original URI did not contain a fragment component.

        """
        # FIXME: by default, getfragment() should return bytes if geturi() returns bytes
        fragment = self.fragment
        if fragment is not None:
            return uridecode(fragment, encoding, errors)
        else:
            return default


class SplitResult(
    collections.namedtuple("SplitResult", "scheme authority path query fragment")
):
    """Base class to hold :func:`urisplit` results."""

    __slots__ = ()  # prevent creation of instance dictionary

    # regex and delimiter constants, defined by SplitResultBytes and SplitResultString
    _RE: re.Pattern
    _COLON: str | bytes
    _SLASH: str | bytes
    _QUEST: str | bytes
    _HASH: str | bytes
    _LBRACKET: str | bytes
    _RBRACKET: str | bytes
    _AT: str | bytes
    _DOT: str | bytes
    _DOTDOT: str | bytes
    _SLASHDOT: str | bytes
    _PERCENT: str | bytes
    _DOT_UPPER: str | bytes
    _DOT_LOWER: str | bytes
    _EMPTY: str | bytes
    _EQ: str | bytes
    _DIGITS: str | bytes

    @property
    def userinfo(self):
        authority = self.authority
        if authority is None:
            return None
        userinfo, present, _ = authority.rpartition(self._AT)
        if present:
            return userinfo
        else:
            return None

    @property
    def host(self):
        return self.__hostport()[0]

    @property
    def port(self):
        return self.__hostport()[1]

    def __hostport(self):
        # a trailing ":" with nothing but ASCII digits after it is the port
        authority = self.authority
        if authority is None:
            return None, None
        _, _, hostinfo = authority.rpartition(self._AT)
        host, present, port = hostinfo.rpartition(self._COLON)
        if present and not port.lstrip(self._DIGITS):
            return host, port
        else:
            return hostinfo, None

    def geturi(self):
        """Return the re-combined version of the original URI reference as a
        string.

        """
        scheme, authority, path, query, fragment = self

        # RFC 3986 5.3. Component Recomposition
        result = []
        if scheme is not None:
            result.extend([scheme, self._COLON])
        if authority is not None:
            result.extend([self._SLASH, self._SLASH, authority])
        result.append(path)
        if query is not None:
            result.extend([self._QUEST, query])
        if fragment is not None:
            result.extend([self._HASH, fragment])
        return self._EMPTY.join(result)

    def getscheme(self, default=None):
        """Return the URI scheme in canonical (lowercase) form, or `default`
        if the original URI reference did not contain a scheme component.

        """
        # FIXME: should getscheme() return bytes if geturi() returns bytes?
        scheme = self.scheme
        if scheme is None:
            return default
        elif isinstance(scheme, bytes):
            return scheme.decode("ascii").lower()
        else:
            return scheme.lower()

    def getauthority(self, default=None, encoding="utf-8", errors="strict"):
        """Return the decoded userinfo, host and port subcomponents of the URI
        authority as a three-item tuple.

        """
        # TBD: (userinfo, host, port) kwargs, default string?
        if default is None:
            default = (None, None, None)
        elif not isinstance(default, collections.abc.Sequence):
            raise TypeError("Invalid default type")
        elif len(default) != 3:
            raise ValueError("Invalid default length")
        # TODO: this could be much more efficient by using a dedicated regex
        return (
            self.getuserinfo(default[0], encoding, errors),
            self.gethost(default[1], errors),
            self.getport(default[2]),
        )

    def getuserinfo(self, default=None, encoding="utf-8", errors="strict"):
        """Return the decoded userinfo subcomponent of the URI authority, or
        `default` if the original URI reference did not contain a
        userinfo field.

        """
        userinfo = self.userinfo
        if userinfo is None:
            return default
        else:
            return uridecode(userinfo, encoding, errors)

    def gethost(self, default=None, errors="strict"):
        """Return the decoded host subcomponent of the URI authority as a
        string or an :mod:`ipaddress` address object, or `default` if
        the original URI reference did not contain a host.

        """
        host = self.host
        if host is None or (not host and default is not None):
            return default
        elif host.startswith(self._LBRACKET) and host.endswith(self._RBRACKET):
            return self.__parse_ip_literal(host[1:-1])
        elif host.startswith(self._LBRACKET) or host.endswith(self._RBRACKET):
            raise ValueError("Invalid host %r: mismatched brackets" % host)
        # RFC 3986 3.2.2: An IPv4address starts with a digit, so other
        # registered names skip the (failing) parse.
        if host and host[0] in self._DIGITS:
            try:
                if isinstance(host, bytes):
                    return ipaddress.IPv4Address(host.decode("ascii"))
                else:
                    return ipaddress.IPv4Address(host)
            except ValueError:
                pass
        # RFC 3986 3.2.2. Host: Non-ASCII characters must first be
        # encoded according to UTF-8 [STD63], and then each octet
        # of the corresponding UTF-8 sequence must be
        # percent-encoded to be represented as URI characters.
        return uridecode(host, "utf-8", errors).lower()

    def getport(self, default=None):
        """Return the port subcomponent of the URI authority as an
        :class:`int`, or `default` if the original URI reference did
        not contain a port or if the port was empty.

        """
        port = self.port
        if port:
            return int(port)
        else:
            return default

    def getpath(self, encoding="utf-8", errors="strict"):
        """Return the normalized decoded URI path."""
        path = self.path
        encoded = self._PERCENT in path
        if encoded:
            # RFC 3986 2.3: "%2E" is equivalent to "."
            path = path.replace(self._DOT_UPPER, self._DOT)
            path = path.replace(self._DOT_LOWER, self._DOT)
        # RFC 3986 3.3: A dot-segment is a complete segment "." or "..", so
        # it follows a "/" or starts the path.  Other paths skip the removal.
        if self._SLASHDOT in path or path.startswith(self._DOT):
            path = self.__remove_dot_segments(path)
        path = uridecode(path, encoding, errors)
        if not encoded:
            return path
        # a decoded "%2F" may complete further dot-segments
        if isinstance(path, bytes):
            if b"/." in path or path.startswith(b"."):
                path = SplitResultBytes.__remove_dot_segments(path)
        elif "/." in path or path.startswith("."):
            path = SplitResultString.__remove_dot_segments(path)
        return path

    def getquery(self, default=None, encoding="utf-8", errors="strict"):
        """Return the decoded query string, or `default` if the original URI
        reference did not contain a query component.

        """
        query = self.query
        if query is None:
            return default
        else:
            return uridecode(query, encoding, errors)

    def getquerydict(self, sep="&", encoding="utf-8", errors="strict"):
        """Split the query component into individual `name=value` pairs
        separated by `sep` and return a dictionary of query variables.
        The dictionary keys are the unique query variable names and
        the values are lists of values for each name.

        """
        result = collections.defaultdict(list)
        for name, value in self.getquerylist(sep, encoding, errors):
            result[name].append(value)
        return result

    def getquerylist(self, sep="&", encoding="utf-8", errors="strict"):
        """Split the query component into individual `name=value` pairs
        separated by `sep`, and return a list of `(name, value)`
        tuples.

        """
        if not self.query:
            return []
        elif isinstance(sep, type(self.query)):
            qsl = self.query.split(sep)
        elif isinstance(sep, bytes):
            qsl = self.query.split(sep.decode("ascii"))
        elif isinstance(sep, str):
            qsl = self.query.split(sep.encode("ascii"))
        else:
            raise TypeError("Invalid separator type: %r" % type(sep))
        result = []
        for parts in [qs.partition(self._EQ) for qs in qsl if qs]:
            name = uridecode(parts[0], encoding, errors)
            if parts[1]:
                value = uridecode(parts[2], encoding, errors)
            else:
                value = None
            result.append((name, value))
        return result

    def getfragment(self, default=None, encoding="utf-8", errors="strict"):
        """Return the decoded fragment identifier, or `default` if the
        original URI reference did not contain a fragment component.

        """
        fragment = self.fragment
        if fragment is None:
            return default
        else:
            return uridecode(fragment, encoding, errors)

    def isuri(self):
        """Return :const:`True` if this is a URI."""
        return self.scheme is not None

    def isabsuri(self):
        """Return :const:`True` if this is an absolute URI."""
        return self.scheme is not None and self.fragment is None

    def isnetpath(self):
        """Return :const:`True` if this is a network-path reference."""
        return self.scheme is None and self.authority is not None

    def isabspath(self):
        """Return :const:`True` if this is an absolute-path reference."""
        return (
            self.scheme is None
            and self.authority is None
            and self.path.startswith(self._SLASH)
        )

    def isrelpath(self):
        """Return :const:`True` if this is a relative-path reference."""
        return (
            self.scheme is None
            and self.authority is None
            and not self.path.startswith(self._SLASH)
        )

    def issamedoc(self):
        """Return :const:`True` if this is a same-document reference."""
        return (
            self.scheme is None
            and self.authority is None
            and not self.path
            and self.query is None
        )

    def transform(self, ref, strict=False):
        """Transform a URI reference relative to `self` into a
        :class:`SplitResult` representing its target URI.

        """
        scheme, authority, path, query, fragment = self._match(ref).groups()

        # RFC 3986 5.2.2. Transform References.  Scheme names are
        # case-insensitive (RFC 3986 3.1).
        if scheme is not None and (
            strict or self.scheme is None or scheme.lower() != self.scheme.lower()
        ):
            path = self.__remove_dot_segments(path)
        elif authority is not None:
            scheme = self.scheme
            path = self.__remove_dot_segments(path)
        elif not path:
            scheme = self.scheme
            authority = self.authority
            path = self.path
            query = self.query if query is None else query
        elif path.startswith(self._SLASH):
            scheme = self.scheme
            authority = self.authority
            path = self.__remove_dot_segments(path)
        else:
            scheme = self.scheme
            authority = self.authority
            path = self.__remove_dot_segments(self.__merge(path))
        return type(self)(scheme, authority, path, query, fragment)

    @classmethod
    def _match(cls, ref):
        return cls._RE.match(ref)

    def __merge(self, path):
        # RFC 3986 5.2.3. Merge Paths
        if self.authority is not None and not self.path:
            return self._SLASH + path
        else:
            parts = self.path.rpartition(self._SLASH)
            return parts[1].join((parts[0], path))

    @classmethod
    def __remove_dot_segments(cls, path):
        # RFC 3986 5.2.4. Remove Dot Segments
        pseg = []
        for s in path.split(cls._SLASH):
            if s == cls._DOT:
                continue
            elif s != cls._DOTDOT:
                pseg.append(s)
            elif len(pseg) == 1 and not pseg[0]:
                continue
            elif pseg and pseg[-1] != cls._DOTDOT:
                pseg.pop()
            else:
                pseg.append(s)
        # adjust for trailing '/.' or '/..'
        if path.rpartition(cls._SLASH)[2] in (cls._DOT, cls._DOTDOT):
            pseg.append(cls._EMPTY)
        if path and len(pseg) == 1 and pseg[0] == cls._EMPTY:
            pseg.insert(0, cls._DOT)
        return cls._SLASH.join(pseg)

    @classmethod
    def __parse_ip_literal(cls, address):
        # RFC 3986 3.2.2: In anticipation of future, as-yet-undefined
        # IP literal address formats, an implementation may use an
        # optional version flag to indicate such a format explicitly
        # rather than rely on heuristic determination.
        #
        #  IP-literal = "[" ( IPv6address / IPvFuture  ) "]"
        #
        #  IPvFuture  = "v" 1*HEXDIG "." 1*( unreserved / sub-delims / ":" )
        #
        # If a URI containing an IP-literal that starts with "v"
        # (case-insensitive), indicating that the version flag is
        # present, is dereferenced by an application that does not
        # know the meaning of that version flag, then the application
        # should return an appropriate error for "address mechanism
        # not supported".
        if isinstance(address, bytes):
            address = address.decode("ascii")
        if address.startswith(("v", "V")):
            raise ValueError("Address mechanism not supported")
        result = ipaddress.IPv6Address(address)
        # RFC 3986 3.2.2: an IPv6address has no zone identifier
        if result.scope_id is not None:
            raise ValueError("Zone identifier not supported")
        return result


# TODO: make private?
class SplitResultBytes(SplitResult):
    __slots__ = ()  # prevent creation of instance dictionary

    # RFC 3986 Appendix B
    _RE = re.compile(
        rb"""
    (?:([A-Za-z][A-Za-z0-9+.-]*):)?  # scheme (RFC 3986 3.1)
    (?://([^/?#]*))?                 # authority
    ([^?#]*)                         # path
    (?:\?([^#]*))?                   # query
    (?:\#(.*))?                      # fragment
    """,
        flags=re.VERBOSE | re.DOTALL,
    )

    # RFC 3986 2.2 gen-delims
    _COLON, _SLASH, _QUEST, _HASH, _LBRACKET, _RBRACKET, _AT = (
        b":",
        b"/",
        b"?",
        b"#",
        b"[",
        b"]",
        b"@",
    )

    # RFC 3986 3.3 dot-segments
    _DOT, _DOTDOT, _SLASHDOT = b".", b"..", b"/."

    _PERCENT, _DOT_UPPER, _DOT_LOWER = b"%", b"%2E", b"%2e"

    _EMPTY, _EQ = b"", b"="

    _DIGITS = b"0123456789"


# TODO: make private?
class SplitResultString(SplitResult):
    __slots__ = ()  # prevent creation of instance dictionary

    # RFC 3986 Appendix B
    _RE = re.compile(
        r"""
    (?:([A-Za-z][A-Za-z0-9+.-]*):)?  # scheme (RFC 3986 3.1)
    (?://([^/?#]*))?                 # authority
    ([^?#]*)                         # path
    (?:\?([^#]*))?                   # query
    (?:\#(.*))?                      # fragment
    """,
        flags=re.VERBOSE | re.DOTALL,
    )

    # RFC 3986 2.2 gen-delims
    _COLON, _SLASH, _QUEST, _HASH, _LBRACKET, _RBRACKET, _AT = (
        ":",
        "/",
        "?",
        "#",
        "[",
        "]",
        "@",
    )

    # RFC 3986 3.3 dot-segments
    _DOT, _DOTDOT, _SLASHDOT = ".", "..", "/."

    _PERCENT, _DOT_UPPER, _DOT_LOWER = "%", "%2E", "%2e"

    _EMPTY, _EQ = "", "="

    _DIGITS = "0123456789"


def uridefrag(uristring):
    """Remove an existing fragment component from a URI reference string."""
    if isinstance(uristring, str):
        parts = uristring.partition("#")
    elif isinstance(uristring, bytes):
        parts = uristring.partition(b"#")
    else:
        raise TypeError("Invalid URI string type: %r" % type(uristring))
    return DefragResult(parts[0], parts[2] if parts[1] else None)


def urisplit(uristring):
    """Split a well-formed URI reference string into a tuple with five
    components corresponding to a URI's general structure::

      <scheme>://<authority>/<path>?<query>#<fragment>

    """
    if isinstance(uristring, bytes):
        result = SplitResultBytes
    else:
        result = SplitResultString
    return result(*result._match(uristring).groups())


def uriunsplit(parts):
    """Combine the elements of a five-item iterable into a URI reference's
    string representation.

    """
    scheme, authority, path, query, fragment = parts
    if isinstance(path, bytes):
        result = SplitResultBytes
    else:
        result = SplitResultString
    return result(scheme, authority, path, query, fragment).geturi()


def urijoin(base, ref, strict=False):
    """Convert a URI reference relative to a base URI to its target URI
    string.

    """
    if isinstance(base, bytes) and not isinstance(ref, bytes):
        base = base.decode()
    elif isinstance(ref, bytes) and not isinstance(base, bytes):
        ref = ref.decode()
    return urisplit(base).transform(ref, strict).geturi()


def isuri(uristring):
    """Return :const:`True` if `uristring` is a URI."""
    return urisplit(uristring).isuri()


def isabsuri(uristring):
    """Return :const:`True` if `uristring` is an absolute URI."""
    return urisplit(uristring).isabsuri()


def isnetpath(uristring):
    """Return :const:`True` if `uristring` is a network-path reference."""
    return urisplit(uristring).isnetpath()


def isabspath(uristring):
    """Return :const:`True` if `uristring` is an absolute-path reference."""
    return urisplit(uristring).isabspath()


def isrelpath(uristring):
    """Return :const:`True` if `uristring` is a relative-path reference."""
    return urisplit(uristring).isrelpath()


def issamedoc(uristring):
    """Return :const:`True` if `uristring` is a same-document reference."""
    return urisplit(uristring).issamedoc()


# RFC 3986 3.1: scheme = ALPHA *( ALPHA / DIGIT / "+" / "-" / "." )
_SCHEME_RE = re.compile(b"[A-Za-z][A-Za-z0-9+.-]*")

# safe component characters
_SAFE_USERINFO = SUB_DELIMS + ":"
_SAFE_HOST = SUB_DELIMS
_SAFE_PATH = SUB_DELIMS + ":@/"
_SAFE_QUERY = SUB_DELIMS + ":@/?"
_SAFE_QUERY_NAME = (SUB_DELIMS + ":@/?").replace("=", "")
_SAFE_FRAGMENT = SUB_DELIMS + ":@/?"


def _scheme(scheme):
    if _SCHEME_RE.fullmatch(scheme):
        return scheme.lower()
    else:
        raise ValueError("Invalid scheme component")


def _splitauthority(authority):
    # RFC 3986 3.2: authority = [ userinfo "@" ] host [ ":" port ]
    if isinstance(authority, bytes):
        userinfo, present, hostport = authority.rpartition(b"@")
        host, sep, port = hostport.rpartition(b":")
        numeric = sep and not port.lstrip(b"0123456789")
    else:
        userinfo, present, hostport = authority.rpartition("@")
        host, sep, port = hostport.rpartition(":")
        numeric = sep and not port.lstrip("0123456789")
    if not numeric:
        host, port = hostport, None
    return (userinfo if present else None, host, port)


def _authority(userinfo, host, port, encoding):
    authority = []

    if userinfo is not None:
        authority.append(uriencode(userinfo, _SAFE_USERINFO, encoding))
        authority.append(b"@")

    if isinstance(host, ipaddress.IPv6Address):
        authority.append(_ipv6address(host))
    elif isinstance(host, ipaddress.IPv4Address):
        authority.append(host.compressed.encode())
    elif isinstance(host, bytes):
        authority.append(_host(host))
    elif isinstance(host, str):
        authority.append(_host(host.encode("utf-8")))
    elif host is not None:
        raise TypeError("Invalid host type: %r" % type(host))

    if isinstance(port, numbers.Number):
        authority.append(_port(str(port).encode()))
    elif isinstance(port, bytes):
        authority.append(_port(port))
    elif isinstance(port, str):
        authority.append(_port(port.encode()))
    elif port is not None:
        raise TypeError("Invalid port type: %r" % type(port))

    return b"".join(authority) if authority else None


def _ipv6address(address):
    # RFC 3986 3.2.2: an IPv6address has no zone identifier
    if address.scope_id is not None:
        raise ValueError("Zone identifier not supported")
    return b"[" + address.compressed.encode() + b"]"


def _ip_literal(address):
    if address.startswith(("v", "V")):
        raise ValueError("Address mechanism not supported")
    else:
        return _ipv6address(ipaddress.IPv6Address(address))


def _host(host):
    # RFC 3986 3.2.3: Although host is case-insensitive, producers and
    # normalizers should use lowercase for registered names and
    # hexadecimal addresses for the sake of uniformity, while only
    # using uppercase letters for percent-encodings.
    if host.startswith(b"[") and host.endswith(b"]"):
        return _ip_literal(host[1:-1].decode())
    # Check for IPv6 addresses as returned by SplitResult.gethost().  Any
    # IPv6 text form contains a ":", so other hosts skip the (failing) parse.
    if b":" in host:
        try:
            address = ipaddress.IPv6Address(host.decode("utf-8"))
        except ValueError:
            pass
        else:
            return _ipv6address(address)
    return uriencode(host.lower(), _SAFE_HOST, "utf-8")


def _port(port):
    # RFC 3986 3.2.3: URI producers and normalizers should omit the
    # port component and its ":" delimiter if port is empty or if its
    # value would be the same as that of the scheme's default.
    if port.lstrip(b"0123456789"):
        raise ValueError("Invalid port subcomponent")
    elif port:
        return b":" + port
    else:
        return b""


def _querylist(items, sep, encoding):
    terms = []
    append = terms.append
    safe = _SAFE_QUERY.replace(sep, "")
    namesafe = _SAFE_QUERY_NAME.replace(sep, "")
    for key, value in items:
        name = uriencode(key, namesafe, encoding)
        if value is None:
            append(name or b"=")
        elif isinstance(value, (bytes, str)):
            append(name + b"=" + uriencode(value, safe, encoding))
        else:
            append(name + b"=" + uriencode(str(value), safe, encoding))
    return sep.encode("ascii").join(terms)


def _querydict(mapping, sep, encoding):
    items = []
    for key, value in mapping.items():
        if isinstance(value, (bytes, str)):
            items.append((key, value))
        elif isinstance(value, collections.abc.Iterable):
            items.extend([(key, v) for v in value])
        else:
            items.append((key, value))
    return _querylist(items, sep, encoding)


def uricompose(
    scheme=None,
    authority=None,
    path="",
    query=None,
    fragment=None,
    userinfo=None,
    host=None,
    port=None,
    querysep="&",
    encoding="utf-8",
):
    """Compose a URI reference string from its individual components."""

    # RFC 3986 3.1: Scheme names consist of a sequence of characters
    # beginning with a letter and followed by any combination of
    # letters, digits, plus ("+"), period ("."), or hyphen ("-").
    # Although schemes are case-insensitive, the canonical form is
    # lowercase and documents that specify schemes must do so with
    # lowercase letters.  An implementation should accept uppercase
    # letters as equivalent to lowercase in scheme names (e.g., allow
    # "HTTP" as well as "http") for the sake of robustness but should
    # only produce lowercase scheme names for consistency.
    if isinstance(scheme, bytes):
        scheme = _scheme(scheme)
    elif isinstance(scheme, str):
        scheme = _scheme(scheme.encode())
    elif scheme is not None:
        raise TypeError("Invalid scheme type: %r" % type(scheme))

    # authority must be string type or three-item sequence
    if authority is None:
        authority = (None, None, None)
    elif isinstance(authority, (bytes, str)):
        authority = _splitauthority(authority)
    elif not isinstance(authority, collections.abc.Sequence):
        raise TypeError("Invalid authority type")
    elif len(authority) != 3:
        raise ValueError("Invalid authority length")
    authority = _authority(
        userinfo if userinfo is not None else authority[0],
        host if host is not None else authority[1],
        port if port is not None else authority[2],
        encoding,
    )

    # RFC 3986 3.3: If a URI contains an authority component, then the
    # path component must either be empty or begin with a slash ("/")
    # character.  If a URI does not contain an authority component,
    # then the path cannot begin with two slash characters ("//").
    path = uriencode(path, _SAFE_PATH, encoding)
    if authority is not None and path and not path.startswith(b"/"):
        raise ValueError("Invalid path with authority component")
    if authority is None and path.startswith(b"//"):
        raise ValueError("Invalid path without authority component")

    # RFC 3986 4.2: A path segment that contains a colon character
    # (e.g., "this:that") cannot be used as the first segment of a
    # relative-path reference, as it would be mistaken for a scheme
    # name.  Such a segment must be preceded by a dot-segment (e.g.,
    # "./this:that") to make a relative-path reference.
    if scheme is None and authority is None and not path.startswith(b"/"):
        if b":" in path.partition(b"/")[0]:
            path = b"./" + path

    # RFC 3986 3.4: The characters slash ("/") and question mark ("?")
    # may represent data within the query component.  Beware that some
    # older, erroneous implementations may not handle such data
    # correctly when it is used as the base URI for relative
    # references (Section 5.1), apparently because they fail to
    # distinguish query data from path data when looking for
    # hierarchical separators.  However, as query components are often
    # used to carry identifying information in the form of "key=value"
    # pairs and one frequently used value is a reference to another
    # URI, it is sometimes better for usability to avoid percent-
    # encoding those characters.
    if not isinstance(querysep, str):
        raise TypeError("Invalid separator type")
    elif len(querysep) != 1:
        raise ValueError("Invalid separator length")
    elif querysep not in _SAFE_QUERY_NAME:  # '=' not allowed as separator
        raise ValueError("Invalid separator character")
    if isinstance(query, (bytes, str)):
        query = uriencode(query, _SAFE_QUERY, encoding)
    elif isinstance(query, collections.abc.Mapping):
        query = _querydict(query, querysep, encoding)
    elif isinstance(query, collections.abc.Iterable):
        query = _querylist(query, querysep, encoding)
    elif query is not None:
        raise TypeError("Invalid query type")

    # RFC 3986 3.5: The characters slash ("/") and question mark ("?")
    # are allowed to represent data within the fragment identifier.
    # Beware that some older, erroneous implementations may not handle
    # this data correctly when it is used as the base URI for relative
    # references.
    if fragment is not None:
        fragment = uriencode(fragment, _SAFE_FRAGMENT, encoding)

    # return URI reference as `str`
    parts = (scheme, authority, path, query, fragment)
    uri = uriunsplit(parts)
    assert isinstance(uri, bytes)
    return uri.decode()
