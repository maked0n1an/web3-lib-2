from dataclasses import dataclass, field

from src.domain.models.account import Account
from src.domain.models.contract import CryptoCurrency
from src.domain.models.network import Network
from src.modules.bridges.stargate.consts import BridgeType


@dataclass(frozen=True, slots=True)
class SwapReturnDTO:
    tx_hash: str
    amount_in: int
    min_amount_out: int


@dataclass(frozen=True, slots=True)
class SwapBaseDTO:
    account: Account

    token_in: CryptoCurrency
    amount_in: int
    token_out: CryptoCurrency


@dataclass(frozen=True, slots=True)
class CrossSwapParams(SwapBaseDTO):
    dst_network: Network

    slippage: float = 0.5
    approve_sleep: tuple[int, int] = field(
        default=(10, 20),
        metadata={
            "description": {"Setting to configure sleep after approve, in seconds"}
        },
    )
    gas_multiplier: float = field(
        default=1.05, metadata={"description": "The gas multiplier to prevent failures"}
    )
    module_multiplier: float = field(
        default=1.0, metadata={"description": "Multiplier for inner module actions"}
    )

    # dst_fee: int | None = field(
    #     default=None,
    #     metadata={
    #         "description": "(optional) Destinate some gas (in Wei) on dst network"
    #     },
    # )
    recipient: str | None = field(
        default=None, metadata={"description": "(optional) Other recipient address"}
    )
    bridge_type: BridgeType | None = field(
        default=None,
        metadata={"description": "(optional) LayerZero mode for crosschain transfers"},
    )
