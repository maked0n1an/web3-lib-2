from dataclasses import dataclass, field

from domain.models.transaction import CallDTO
from src.core.enums import TokenSymbol
from src.domain.models.contract import Contract, IContract


@dataclass(frozen=True, slots=True)
class BridgePayload:
    call: CallDTO
    min_amount_out: int


@dataclass(frozen=True, slots=True)
class NetworkSettings:
    lz_chain_id: int
    router: Contract
    pools: dict[TokenSymbol, IContract]

    # ID of pools in Stargate
    pool_ids: dict[TokenSymbol, int] | None = field(
        default=None, metadata={"description": "Related to Stargate V1, obsolete"}
    )
    alt_pools: dict[TokenSymbol, str] | None = field(
        default=None, metadata={"description": "Related to Stargate V1, obsolete"}
    )
