from src.core.enums import NetworkName
from src.core.exceptions import InsufficientFundsError
from src.domain.interfaces import (
    ITokenService,
    ITokenTransferContext,
)
from src.domain.models.contract import Coin, CryptoCurrency, TokenContract
from src.domain.models.transaction import CallDTO, TransactionDTO
from src.infrastructure.gateways.eth import EthGateway


class ERC20TokenService(ITokenService):
    """
    Сервис для работы с токенами ERC-20
    Не хранит состояние (stateless), использует Web3Gateway для общения с сетью.
    """

    def __init__(self, gateway: EthGateway, network_name: NetworkName):
        self._gateway = gateway
        self._network_name = network_name

    async def ensure_sufficient_balance(self, ctx: ITokenTransferContext) -> None:
        if isinstance(ctx.token_in, TokenContract):
            balance = await self.get_balance(ctx.token_in, ctx.account.address)
        else:
            balance = await self._gateway.get_balance(ctx.account.address)

        if balance < ctx.amount_in:
            divider = 10**ctx.token_in.decimals
            raise InsufficientFundsError(
                f"[{ctx.account.account_id}] Inssufficient {ctx.token_in.symbol} balance on "
                f"{self._network_name}: required {ctx.amount_in / divider:.4f},"
                f"available {balance / divider:.4f}"
            )

    async def check_and_set_allowance(
        self,
        contract: CryptoCurrency,
        owner_address: str,
        spender_address: str,
        amount: int,
    ) -> TransactionDTO | None:
        if isinstance(contract, Coin):
            return None

        current_allowance = await self.get_allowance(
            contract, owner_address, spender_address
        )

        if current_allowance >= amount:
            return

        approve_call = self.build_approve_call(contract, spender_address, amount)
        approve_dto = self._gateway.build_transaction(approve_call)
        return approve_dto

    async def get_allowance(
        self, contract: TokenContract, owner_address: str, spender_address: str
    ) -> int:
        allowance: int = await self._gateway.read_contract(
            address=contract.address,
            abi=contract.abi,
            function_name="allowance",
            args=[owner_address, spender_address],
        )
        return allowance

    async def get_balance(self, contract: TokenContract, account_address: str) -> int:
        balance = await self._gateway.read_contract(
            address=contract.address,
            abi=contract.abi,
            function_name="balanceOf",
            args=[account_address],
        )
        return balance

    async def get_symbol(self, contract: TokenContract) -> str:
        symbol: str = await self._gateway.read_contract(
            address=contract.address,
            function_name="symbol",
            abi=contract.abi,
        )
        return symbol

    def build_approve_call(
        self, contract: TokenContract, spender_address: str, amount: int
    ) -> CallDTO:
        return CallDTO(
            address=contract.address,
            function_name="approve",
            args=[spender_address, amount],
            abi=contract.abi,
            value=0,
        )

    def build_transfer_call(
        self,
        contract: TokenContract,
        to_address: str,
        amount: int,
    ) -> CallDTO:
        return CallDTO(
            address=contract.address,
            function_name="transfer",
            args=[to_address, amount],
            abi=contract.abi,
            value=0,
        )
