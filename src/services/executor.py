import asyncio

from src.core.exceptions import InsufficientFundsError
from src.domain.models.account import Account
from src.domain.models.transaction import TransactionDTO
from src.infrastructure.gateways.eth import EthGateway
from src.services.signer import EthSignerService
from src.services.tx_builder import TransactionBuilderService


class TransactionExecutor:
    def __init__(
        self,
        gateway: EthGateway,
        builder: TransactionBuilderService,
        signer: EthSignerService,
    ):
        self.builder = builder
        self._gateway = gateway
        self._signer = signer

    async def execute(
        self,
        account: Account,
        raw_tx: TransactionDTO,
        gas_multiplier: float = 1.05,
        wait_confirmation: bool = True,
    ) -> str:
        full_tx = await self.builder.prepare_full_tx(
            tx=raw_tx, from_address=account.address, gas_multiplier=gas_multiplier
        )

        signed_tx = self._signer.sign_transaction(account=account, transaction=full_tx)

        tx_hash = await self._gateway.broadcast_transaction(signed_tx)

        if wait_confirmation:
            is_success = await self._gateway.is_tx_confirmed(tx_hash)
            if not is_success:
                raise RuntimeError(f"Transaction {tx_hash} reverted on-chain")

        return tx_hash

    async def ensure_sufficient_gas_for_batch(
        self,
        account: Account,
        tx_pair: tuple[TransactionDTO, ...],
        gas_multiplier: float = 1.05,
    ) -> None:
        gas_price, native_balance = await asyncio.gather(
            self._gateway.get_gas_price(),
            self._gateway.get_balance(address=account.address),
        )

        total_gas_cost = 0
        total_tx_value = 0

        for tx in tx_pair:
            tx_dict = tx.to_dict()
            tx_dict["from"] = account.address

            estimated_units = await self._gateway.estimate_gas(tx_dict=tx_dict)

            safe_units = int(estimated_units * gas_multiplier)
            total_gas_cost += safe_units * gas_price
            total_tx_value += tx.value

        total_required_native = total_gas_cost + total_tx_value

        if total_required_native > native_balance:
            coin_symbol = self._gateway.network.coin_symbol
            divider = 10**self._gateway.network.decimals

            raise InsufficientFundsError(
                f"Insufficient native gas balance on {self._gateway.network.name}: "
                f"required {total_required_native / divider:.6f} {coin_symbol} (gas "
                f"{total_gas_cost / divider:.6f} {coin_symbol} + value {total_tx_value / divider:.6f} "
                f"{coin_symbol}), available: {native_balance / divider:.6f} {coin_symbol}"
            )
