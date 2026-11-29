import typing
from importlib import metadata

import httpx
import pytest

from whop_sdk import AsyncWhop, Whop
from whop_sdk.core.api_error import ApiError

OURS = f"whop_sdk/{metadata.version('whop-sdk')}"


def recorder() -> typing.Tuple[typing.List[httpx.Request], httpx.MockTransport]:
    sent: typing.List[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(401, json={"error": {"message": "recorded"}})

    return sent, httpx.MockTransport(handle)


def user_agent_sent(client: Whop, sent: typing.List[httpx.Request]) -> str:
    with pytest.raises(ApiError):
        client.users.me()
    return sent[-1].headers["User-Agent"]


def test_sends_its_own_user_agent_through_a_client_that_names_none():
    sent, transport = recorder()
    client = Whop(token="sk_test", httpx_client=httpx.Client(transport=transport))
    assert user_agent_sent(client, sent) == OURS


def test_keeps_the_user_agent_the_callers_client_names():
    sent, transport = recorder()
    client = Whop(token="sk_test", httpx_client=httpx.Client(transport=transport, headers={"User-Agent": "myapp/1.0"}))
    assert user_agent_sent(client, sent) == "myapp/1.0"


def test_the_sdk_clients_headers_win_over_the_callers_client():
    sent, transport = recorder()
    client = Whop(
        token="sk_test",
        headers={"User-Agent": "override/2.0"},
        httpx_client=httpx.Client(transport=transport, headers={"User-Agent": "myapp/1.0"}),
    )
    assert user_agent_sent(client, sent) == "override/2.0"


async def test_keeps_the_user_agent_the_callers_async_client_names():
    sent, transport = recorder()
    client = AsyncWhop(
        token="sk_test", httpx_client=httpx.AsyncClient(transport=transport, headers={"User-Agent": "myapp/1.0"})
    )
    with pytest.raises(ApiError):
        await client.users.me()
    assert sent[-1].headers["User-Agent"] == "myapp/1.0"


async def test_sends_its_own_user_agent_through_an_async_client_that_names_none():
    sent, transport = recorder()
    client = AsyncWhop(token="sk_test", httpx_client=httpx.AsyncClient(transport=transport))
    with pytest.raises(ApiError):
        await client.users.me()
    assert sent[-1].headers["User-Agent"] == OURS
