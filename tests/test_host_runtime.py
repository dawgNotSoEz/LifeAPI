import pytest

from apps.host.runtime import HostError, bind, reserve


def test_auto_skips_occupied_port() -> None:
    with reserve(0) as existing:
        port = existing.getsockname()[1]
        with pytest.raises(HostError, match="unavailable"):
            bind(port, 3210)
        with bind(0, port) as alternate:
            assert alternate.getsockname()[0] == "127.0.0.1"
            assert alternate.getsockname()[1] != port
    with bind(0, port) as reused:
        assert reused.getsockname()[1] == port


@pytest.mark.parametrize("port", [-1, 80, 6000, 6667, 65536])
def test_invalid_or_browser_blocked_port(port: int) -> None:
    with pytest.raises(HostError):
        bind(port, 3210)
