from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from typing import Any, Literal

from src.core.consts import ABI, HexStr
from src.core.enums import TxType


@dataclass
class BaseTransactionDTO(ABC):
    to: str
    data: HexStr
    value: int
    chainId: int
    
    nonce: int | None = None
    gas: int | None = None

    @property
    @abstractmethod
    def type(self) -> Literal[0, 2]:
        raise NotImplementedError()

    def to_dict(self) -> dict[str, Any]:
        payload = {k: v for k, v in asdict(self).items() if v is not None}
        payload["type"] = self.type
        return payload


@dataclass
class LegacyTransactionDTO(BaseTransactionDTO):
    gasPrice: int | None = None

    @property
    def type(self):
        return TxType.LEGACY.value


@dataclass
class EIP1559TransactionDTO(BaseTransactionDTO):
    maxFeePerGas: int | None = None
    maxPriorityFeePerGas: int | None = None

    @property
    def type(self):
        return TxType.EIP1559.value


TransactionDTO = LegacyTransactionDTO | EIP1559TransactionDTO


@dataclass(frozen=True, slots=True)
class CallDTO:
    address: str = field(metadata={"description": "Contract address"})
    abi: ABI = field(metadata={"description": "Contract ABI"})
    function_name: str = field(metadata={"description": "Function to be executed"})
    args: Sequence[Any] = field(metadata={"description": "Function input args"})
    value: int = field(metadata={"description": "'value' in tx_dict"})
