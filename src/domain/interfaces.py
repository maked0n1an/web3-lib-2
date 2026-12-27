from abc import ABC
from typing import Protocol

from src.core.logger import Logger
from src.domain.models.account import Account
from src.domain.models.contract import Contract, CryptoCurrency, TokenContract
from src.domain.models.network import Network
from src.domain.models.swap import CrossSwapParams, SwapReturnDTO
from src.domain.models.transaction import CallDTO, TransactionDTO
from src.infrastructure.gateways.eth import EthGateway
from src.services.executor import TransactionExecutor


class ITokenTransferContext(Protocol):
    """Контракт любого объекта, содержащего данные для перемещения токена."""

    @property
    def account(self) -> Account: ...

    @property
    def token_in(self) -> CryptoCurrency: ...

    @property
    def amount_in(self) -> int: ...


class ITokenService(Protocol):
    async def ensure_sufficient_balance(self, ctx: ITokenTransferContext) -> None: ...

    async def get_allowance(
        self, contract: TokenContract, owner_address: str, spender_address: str
    ) -> int: ...

    async def get_balance(
        self, contract: TokenContract, account_address: str
    ) -> int: ...

    async def get_symbol(self, contract: TokenContract) -> str: ...

    async def check_and_set_allowance(
        self,
        contract: CryptoCurrency,
        owner_address: str,
        spender_address: str,
        amount: int,
    ) -> TransactionDTO | None: ...

    def build_approve_call(
        self, contract: TokenContract, spender_address: str, amount: int
    ) -> CallDTO: ...

    def build_transfer_call(
        self, contract: TokenContract, to_address: str, amount: int
    ) -> CallDTO: ...


class ISwapper(Protocol):
    async def swap(
        self,
        account: Account,
        token_in: TokenContract,
        token_out: TokenContract,
        amount: int,
        slippage: float = 0.5,
    ) -> SwapReturnDTO:
        """
        Returns tx_hash of completed swap.
        """
        ...


class IBridger(Protocol):
    async def bridge(
        self,
        account: Account,
        token: Contract,
        amount: int,
        to_network: Network,
        to_address: str | None = None,
    ) -> SwapReturnDTO:
        """
        Returns tx_hash of completed bridge
        """
        ...


class ICrossChainSwapper(Protocol):
    async def cross_chain_swap(self, params: CrossSwapParams) -> SwapReturnDTO:
        """
        Executes a cross-chain swap. Returns tx_hash in src network.
        """
        ...


class BaseModule(ABC):
    def __init__(
        self,
        gateway: EthGateway,
        executor: TransactionExecutor,
        token_service: ITokenService,
        network: Network,
        logger: Logger,
    ):
        self._gateway = gateway
        self._executor = executor
        self._token_service = token_service
        self.network = network
        self.logger = logger
