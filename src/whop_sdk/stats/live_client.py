from __future__ import annotations

import typing

import whop_sdk.stats.client as generated
from whop_sdk.lib.live import resource

if typing.TYPE_CHECKING:
    from whop_sdk.stats.cohorts.live_client import AsyncCohortsClient, CohortsClient
    from whop_sdk.stats.reports.live_client import AsyncReportsClient, ReportsClient
    from whop_sdk.stats.time_series.live_client import AsyncTimeSeriesClient, TimeSeriesClient


class StatsClient(generated.StatsClient):
    @property
    def cohorts(self) -> CohortsClient:
        from whop_sdk.stats.cohorts.live_client import CohortsClient

        return resource(self, CohortsClient)

    @property
    def reports(self) -> ReportsClient:
        from whop_sdk.stats.reports.live_client import ReportsClient

        return resource(self, ReportsClient)

    @property
    def time_series(self) -> TimeSeriesClient:
        from whop_sdk.stats.time_series.live_client import TimeSeriesClient

        return resource(self, TimeSeriesClient)


class AsyncStatsClient(generated.AsyncStatsClient):
    @property
    def cohorts(self) -> AsyncCohortsClient:
        from whop_sdk.stats.cohorts.live_client import AsyncCohortsClient

        return resource(self, AsyncCohortsClient)

    @property
    def reports(self) -> AsyncReportsClient:
        from whop_sdk.stats.reports.live_client import AsyncReportsClient

        return resource(self, AsyncReportsClient)

    @property
    def time_series(self) -> AsyncTimeSeriesClient:
        from whop_sdk.stats.time_series.live_client import AsyncTimeSeriesClient

        return resource(self, AsyncTimeSeriesClient)
