import pytest

from jonathan_davinci_mcp.direct import DirectSession
from jonathan_davinci_mcp.session import clear_session, set_session
from tests.fake_resolve import build


@pytest.fixture
def resolve():
    fake = build()
    set_session(DirectSession(fake))
    yield fake
    clear_session()
