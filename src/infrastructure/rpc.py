from dataclasses import dataclass
from logging import Logger

from src.core.exceptions import RPCConnectionError


@dataclass
class RPCNode:
    url: str
    is_active: bool = True


class RPCFailoverManager:
    def __init__(self, rpc_urls: list[str], logger: Logger):
        if not rpc_urls:
            raise ValueError("RPC URLs list cannot be empty")

        self.logger = logger
        self._nodes: list[RPCNode] = [RPCNode(url=rpc) for rpc in rpc_urls]
        self._current_node: RPCNode = self._nodes[0]

    @property
    def node_url(self) -> str:
        return self._current_node.url

    def change_url(self, failed_url: str, error: Exception) -> str:
        is_new_url = False

        for node in self._nodes:
            if node.url == failed_url:
                node.is_active = False
                self.logger.error(
                    f"The current RPC ({failed_url!r}) is currently N/A", exc_info=error
                )
                is_new_url = True
            if is_new_url and node.is_active:
                self._current_node = node
                self.logger.warning(f"Switched to next RPC: {node.url}")
                return node.url

        raise RPCConnectionError("There are no available active RPC URLs")

    def reset_failed_nodes(self) -> None:
        for url in self._nodes:
            url.is_active = True
        self.logger.info("All failed nodes have been reset.")
