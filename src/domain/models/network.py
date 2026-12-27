from dataclasses import dataclass, field
from typing import Literal

from src.core.enums import NetworkName, TokenSymbol, TxType
from src.domain.models.contract import Coin


@dataclass(frozen=True, slots=True)
class Network:
    """Pure data about one EVM network."""

    name: NetworkName
    chain_id: int
    explorer_url: str = field(metadata={"help": "Explorer URL"})
    rpc_urls: list[str] = field(metadata={"help": "RPC URL"})
    tx_type: TxType = TxType.EIP1559
    is_testnet: bool = False
    coin_symbol: TokenSymbol = field(
        default=TokenSymbol.ETH, kw_only=True, metadata={"help": "Native coin symbol"}
    )
    decimals: Literal[6, 8, 9, 18] = field(
        default=18, kw_only=True, metadata={"help": "Native coin decimals"}
    )

    @property
    def native_coin(self) -> "Coin":
        return Coin(symbol=self.coin_symbol, decimals=self.decimals)

    def __str__(self) -> str:
        return self.name
