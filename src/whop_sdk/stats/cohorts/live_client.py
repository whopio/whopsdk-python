from __future__ import annotations

import typing

import whop_sdk.stats.cohorts.client as generated
from whop_sdk.core.request_options import RequestOptions
from whop_sdk.lib import live as _live
from whop_sdk.stats.cohorts.types.build_cohorts_request_interval import BuildCohortsRequestInterval
from whop_sdk.stats.cohorts.types.build_cohorts_request_mode import BuildCohortsRequestMode
from whop_sdk.stats.cohorts.types.build_cohorts_response import BuildCohortsResponse


class CohortsClient(generated.CohortsClient):
    def watch_build(
        self,
        metric: str,
        *,
        anchor: str,
        interval: BuildCohortsRequestInterval,
        additional_metrics: typing.Optional[str] = None,
        mode: typing.Optional[BuildCohortsRequestMode] = None,
        account_id: typing.Optional[str] = None,
        user_id: typing.Optional[str] = None,
        period: typing.Optional[str] = None,
        from_: typing.Optional[str] = None,
        to: typing.Optional[str] = None,
        ages: typing.Optional[str] = None,
        request_options: typing.Optional[RequestOptions] = None,
        max_backoff: float = _live.DEFAULT_MAX_BACKOFF,
        on_disconnect: typing.Optional[_live.OnDisconnect] = None,
    ) -> _live.LiveStream[BuildCohortsResponse]:
        """``build``'s answer now and each time it changes, until the stream closes for good."""
        return _live.watch(
            self.build,
            {
                "metric": metric,
                "anchor": anchor,
                "interval": interval,
                "additional_metrics": additional_metrics,
                "mode": mode,
                "account_id": account_id,
                "user_id": user_id,
                "period": period,
                "from_": from_,
                "to": to,
                "ages": ages,
                "request_options": request_options,
            },
            max_backoff=max_backoff,
            on_disconnect=on_disconnect,
        )

    def wait_for_build(
        self,
        metric: str,
        *,
        anchor: str,
        interval: BuildCohortsRequestInterval,
        additional_metrics: typing.Optional[str] = None,
        mode: typing.Optional[BuildCohortsRequestMode] = None,
        account_id: typing.Optional[str] = None,
        user_id: typing.Optional[str] = None,
        period: typing.Optional[str] = None,
        from_: typing.Optional[str] = None,
        to: typing.Optional[str] = None,
        ages: typing.Optional[str] = None,
        request_options: typing.Optional[RequestOptions] = None,
        until: typing.Callable[[BuildCohortsResponse], bool],
        fail_when: typing.Optional[typing.Callable[[BuildCohortsResponse], bool]] = None,
        timeout: typing.Optional[float] = _live.DEFAULT_WAIT_FOR_TIMEOUT,
        max_backoff: float = _live.DEFAULT_MAX_BACKOFF,
        on_disconnect: typing.Optional[_live.OnDisconnect] = None,
    ) -> BuildCohortsResponse:
        """The first of ``build``'s answers that ``until`` accepts, the current one included."""
        return _live.wait_for(
            self.build,
            {
                "metric": metric,
                "anchor": anchor,
                "interval": interval,
                "additional_metrics": additional_metrics,
                "mode": mode,
                "account_id": account_id,
                "user_id": user_id,
                "period": period,
                "from_": from_,
                "to": to,
                "ages": ages,
                "request_options": request_options,
            },
            until=until,
            fail_when=fail_when,
            timeout=timeout,
            max_backoff=max_backoff,
            on_disconnect=on_disconnect,
        )


class AsyncCohortsClient(generated.AsyncCohortsClient):
    def watch_build(
        self,
        metric: str,
        *,
        anchor: str,
        interval: BuildCohortsRequestInterval,
        additional_metrics: typing.Optional[str] = None,
        mode: typing.Optional[BuildCohortsRequestMode] = None,
        account_id: typing.Optional[str] = None,
        user_id: typing.Optional[str] = None,
        period: typing.Optional[str] = None,
        from_: typing.Optional[str] = None,
        to: typing.Optional[str] = None,
        ages: typing.Optional[str] = None,
        request_options: typing.Optional[RequestOptions] = None,
        max_backoff: float = _live.DEFAULT_MAX_BACKOFF,
        on_disconnect: typing.Optional[_live.OnDisconnect] = None,
    ) -> _live.AsyncLiveStream[BuildCohortsResponse]:
        """``build``'s answer now and each time it changes, until the stream closes for good."""
        return _live.async_watch(
            self.build,
            {
                "metric": metric,
                "anchor": anchor,
                "interval": interval,
                "additional_metrics": additional_metrics,
                "mode": mode,
                "account_id": account_id,
                "user_id": user_id,
                "period": period,
                "from_": from_,
                "to": to,
                "ages": ages,
                "request_options": request_options,
            },
            max_backoff=max_backoff,
            on_disconnect=on_disconnect,
        )

    async def wait_for_build(
        self,
        metric: str,
        *,
        anchor: str,
        interval: BuildCohortsRequestInterval,
        additional_metrics: typing.Optional[str] = None,
        mode: typing.Optional[BuildCohortsRequestMode] = None,
        account_id: typing.Optional[str] = None,
        user_id: typing.Optional[str] = None,
        period: typing.Optional[str] = None,
        from_: typing.Optional[str] = None,
        to: typing.Optional[str] = None,
        ages: typing.Optional[str] = None,
        request_options: typing.Optional[RequestOptions] = None,
        until: typing.Callable[[BuildCohortsResponse], bool],
        fail_when: typing.Optional[typing.Callable[[BuildCohortsResponse], bool]] = None,
        timeout: typing.Optional[float] = _live.DEFAULT_WAIT_FOR_TIMEOUT,
        max_backoff: float = _live.DEFAULT_MAX_BACKOFF,
        on_disconnect: typing.Optional[_live.OnDisconnect] = None,
    ) -> BuildCohortsResponse:
        """The first of ``build``'s answers that ``until`` accepts, the current one included."""
        return await _live.async_wait_for(
            self.build,
            {
                "metric": metric,
                "anchor": anchor,
                "interval": interval,
                "additional_metrics": additional_metrics,
                "mode": mode,
                "account_id": account_id,
                "user_id": user_id,
                "period": period,
                "from_": from_,
                "to": to,
                "ages": ages,
                "request_options": request_options,
            },
            until=until,
            fail_when=fail_when,
            timeout=timeout,
            max_backoff=max_backoff,
            on_disconnect=on_disconnect,
        )
