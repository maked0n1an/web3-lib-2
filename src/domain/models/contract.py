from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Literal, Protocol

from src.core.consts import ABI, ERC_20_ABI
from src.core.enums import TokenSymbol


class IContract(Protocol):
    @property
    def name(self) -> str: ...

    @property
    def address(self) -> str: ...

    @property
    def abi(self) -> ABI: ...


@dataclass(frozen=True, slots=True, kw_only=True)
class Contract:
    name: str
    address: str
    abi: ABI


@dataclass(frozen=True, slots=True)
class Asset(ABC):
    symbol: TokenSymbol
    decimals: Literal[6, 8, 9, 18]

    @property
    @abstractmethod
    def is_coin(self) -> bool:
        raise NotImplementedError()


@dataclass(frozen=True, slots=True)
class Coin(Asset):
    @property
    def is_coin(self) -> Literal[True]:
        return True


@dataclass(frozen=True, slots=True)
class TokenContract(Asset):
    name: str
    address: str
    abi: ABI = field(default_factory=lambda: ERC_20_ABI)

    @property
    def is_coin(self) -> Literal[False]:
        return False

    def __post_init__(self) -> None:
        if not 0 <= self.decimals <= 18:
            raise ValueError(
                f"Bad decimals for {self.symbol} on {self.address}: {self.decimals}"
            )


CryptoCurrency = Coin | TokenContract
