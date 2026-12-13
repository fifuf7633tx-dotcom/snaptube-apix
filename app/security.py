"""URL validation: blocks SSRF (private/loopback/link-local targets)."""
import ipaddress
import socket
from urllib.parse import urlparse


class UnsafeUrl(ValueError):
    pass


def validate_public_url(url: str) -> str:
    if not isinstance(url, str) or len(url) > 2048:
        raise UnsafeUrl("invalid url")
    url = url.strip()
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        raise UnsafeUrl("only http/https allowed")
    if not p.hostname:
        raise UnsafeUrl("missing host")
    try:
        infos = socket.getaddrinfo(p.hostname, p.port or (443 if p.scheme == "https" else 80))
    except socket.gaierror:
        raise UnsafeUrl("host cannot be resolved")
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved
                or ip.is_multicast or ip.is_unspecified):
            raise UnsafeUrl("target address not allowed")
    return url
