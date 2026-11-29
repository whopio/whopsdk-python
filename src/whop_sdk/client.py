from __future__ import annotations

import typing

import whop_sdk.base_client as generated
from whop_sdk.lib.live import resource

if typing.TYPE_CHECKING:
    from whop_sdk.stats.live_client import AsyncStatsClient, StatsClient


class Whop(generated.BaseWhop):
    @property
    def stats(self) -> StatsClient:
        from whop_sdk.stats.live_client import StatsClient

        return resource(self, StatsClient)


class AsyncWhop(generated.AsyncBaseWhop):
    @property
    def stats(self) -> AsyncStatsClient:
        from whop_sdk.stats.live_client import AsyncStatsClient

        return resource(self, AsyncStatsClient)
