import pytest
from app.security import UnsafeUrl, validate_public_url


@pytest.mark.parametrize("u", [
    "file:///etc/passwd", "ftp://x.com/a", "http://127.0.0.1/", "http://localhost:8080/",
    "http://169.254.169.254/latest/meta-data/", "http://10.0.0.5/", "http://[::1]/", "http:///x", "",
])
def test_blocked(u):
    with pytest.raises(UnsafeUrl):
        validate_public_url(u)
