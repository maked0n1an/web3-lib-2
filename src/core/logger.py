import logging

from src.domain.models.contract import Asset
from src.domain.models.network import Network


class Logger:
    def __init__(self, logger: logging.Logger):
        self._logger = logger

    @staticmethod
    def to_human_readable(amount: int, decimals: int) -> float:
        return amount / 10**decimals

    @staticmethod
    def get_tx_link(network: Network, tx_hash: str) -> str:
        base_url = network.explorer_url.rstrip("/")
        return f"{base_url}/tx/{tx_hash}"

    def log_approval(
        self,
        network: Network,
        token: Asset,
        amount: int,
        account_id: int | None = None,
    ) -> None:
        amount_fmt = self.to_human_readable(amount, token.decimals)
        acc_info = f"[{account_id}]" if account_id else ""
        self._logger.info(
            f"{acc_info} Approved {amount_fmt:.4f} {token.symbol} on {network.name!r}"
        )

    def log_crosschain_swap(
        self,
        src_network: Network,
        dst_network: Network,
        token_in: Asset,
        token_out: Asset,
        amount_in: int,
        amount_out: int,
        tx_hash: str,
        protocol: str,
    ):
        src_amount = self.to_human_readable(amount_in, token_in.decimals)
        dst_amount = self.to_human_readable(amount_out, token_out.decimals)
        tx_link = f"{src_network.explorer_url}/tx/{tx_hash}"

        self._logger.info(
            f"[{protocol}] Bridged {src_amount} {token_in.symbol} in {src_network.name!r} -> "
            f"{dst_amount} {token_out.symbol} in {dst_network.name!r}: {tx_link}"
        )
