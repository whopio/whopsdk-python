"""The client wrappers the SDK's clients are built with.

Fern's wrappers send `User-Agent: whop_sdk/<version>` on every request. A request's headers win over
its httpx client's, so that would override a User-Agent the caller set on the client they pass in.
These leave it out when that client names one of its own (anything but httpx's default
`python-httpx/...`); `headers=` on the SDK client still wins.

Fern calls a `token` with nothing about the client it is for, so these also give the OIDC helper's
tokens (lib/oidc.py) the API the client uses.

base_client.py imports its wrappers from here, under Fern's own names, so the lines that build them
are Fern's still (sdks/python/patches.ts in whop-monorepo).
"""

import typing

import httpx

from ..core.client_wrapper import AsyncClientWrapper as _AsyncClientWrapper
from ..core.client_wrapper import BaseClientWrapper
from ..core.client_wrapper import SyncClientWrapper as _SyncClientWrapper
from ..environment import WhopEnvironment
from .oidc import token_for_client


def _names_user_agent(client: typing.Union[httpx.Client, httpx.AsyncClient]) -> bool:
    agent = client.headers.get("User-Agent")
    return agent is not None and not agent.startswith("python-httpx/")


def _without_default_user_agent(wrapper: BaseClientWrapper, headers: typing.Dict[str, str]) -> typing.Dict[str, str]:
    if "User-Agent" not in (wrapper.get_custom_headers() or {}):
        headers.pop("User-Agent", None)
    return headers


class SyncClientWrapper(_SyncClientWrapper):
    def __init__(
        self,
        *,
        httpx_client: httpx.Client,
        environment: WhopEnvironment,
        token: typing.Optional[typing.Union[str, typing.Callable[[], str]]] = None,
        **options: typing.Any,
    ) -> None:
        self._caller_user_agent = _names_user_agent(httpx_client)
        super().__init__(
            httpx_client=httpx_client,
            environment=environment,
            token=token_for_client(token, environment.api),
            **options,
        )

    def get_headers(self, *, include_token: bool = True) -> typing.Dict[str, str]:
        headers = super().get_headers(include_token=include_token)
        return _without_default_user_agent(self, headers) if self._caller_user_agent else headers


class AsyncClientWrapper(_AsyncClientWrapper):
    def __init__(
        self,
        *,
        httpx_client: httpx.AsyncClient,
        environment: WhopEnvironment,
        token: typing.Optional[typing.Union[str, typing.Callable[[], str]]] = None,
        async_token: typing.Optional[typing.Callable[[], typing.Awaitable[str]]] = None,
        **options: typing.Any,
    ) -> None:
        self._caller_user_agent = _names_user_agent(httpx_client)
        super().__init__(
            httpx_client=httpx_client,
            environment=environment,
            token=token_for_client(token, environment.api),
            async_token=token_for_client(async_token, environment.api),
            **options,
        )

    def get_headers(self, *, include_token: bool = True) -> typing.Dict[str, str]:
        headers = super().get_headers(include_token=include_token)
        return _without_default_user_agent(self, headers) if self._caller_user_agent else headers
