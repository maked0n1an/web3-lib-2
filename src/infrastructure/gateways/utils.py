from collections.abc import Awaitable, Callable, Sequence
from functools import wraps
from typing import Any, Concatenate, ParamSpec, TypeVar

import aiohttp
from web3 import Web3
from web3.exceptions import Web3Exception

from src.core.exceptions import RPCConnectionError
from src.infrastructure.gateways.eth import EthGateway

P = ParamSpec("P")
R = TypeVar("R")


def retry_on_network_error[**P, R](
    func: Callable[Concatenate["EthGateway", P], Awaitable[R]],
) -> Callable[Concatenate["EthGateway", P], Awaitable[R]]:
    @wraps(func)
    async def wrapper(self: "EthGateway", *args: P.args, **kwargs: P.kwargs) -> R:
        last_exception: Exception | None = None

        for attempt in range(self.max_retries):
            try:
                return await func(self, *args, **kwargs)
            except (aiohttp.ClientError, aiohttp.ConnectionTimeoutError) as e:
                last_exception = e
                try:
                    self.rotate_rpc(error=e, curr_attempt=attempt)
                except RPCConnectionError as manager_err:
                    raise RPCConnectionError(
                        f"Network {self.network.name!r} is completely unreachable: {manager_err}"
                    ) from e

            except Web3Exception as e:
                raise RPCConnectionError(
                    f"Network {self.network.name!r} contract/logic error: {e}"
                )

        raise RPCConnectionError(
            f"Network {self.network.name!r} failed after {self.max_retries} retries. Last exception: {last_exception}"
        )

    return wrapper


def walk_and_transform(
    data: Sequence[Any] | dict[str, Any] | str,
    transform_fn: Callable[[Any], Any],
) -> Any:
    if isinstance(data, list):
        return [walk_and_transform(item, transform_fn) for item in data]
    if isinstance(data, tuple):
        return tuple(walk_and_transform(item, transform_fn) for item in data)
    if isinstance(data, set):
        return {walk_and_transform(item, transform_fn) for item in data}
    if isinstance(data, dict):
        return {k: walk_and_transform(v, transform_fn) for k, v in data.items()}
    return transform_fn(data)


def normalize_evm_arg(val: Any) -> Any:
    if isinstance(val, str) and Web3.is_address(val):
        return Web3.to_checksum_address(val)
    return val
