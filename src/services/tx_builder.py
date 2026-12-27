import asyncio

from src.domain.models.transaction import (
    EIP1559TransactionDTO,
    LegacyTransactionDTO,
    TransactionDTO,
)
from src.infrastructure.gateways.eth import EthGateway


class TransactionBuilderService:
    def __init__(self, gateway: EthGateway):
        self.gateway = gateway

    async def prepare_full_tx(
        self, tx: TransactionDTO, from_address: str, gas_multiplier: float = 1.05
    ) -> TransactionDTO:
        await asyncio.gather(
            self._set_gas_price_based_on_tx_type(tx), self._set_nonce(tx, from_address)
        )

        await self._set_gas(tx, from_address, gas_multiplier)
        return tx

    async def _set_gas_price_based_on_tx_type(self, tx: TransactionDTO) -> None:
        match tx:
            case LegacyTransactionDTO():
                gas_price = await self.gateway.get_gas_price()
                tx.gasPrice = gas_price
            case EIP1559TransactionDTO():
                base_fee, max_priority_fee = await asyncio.gather(
                    self.gateway.get_base_fee(),
                    self.gateway.get_max_priority_fee(),
                )
                tx.maxFeePerGas = base_fee + max_priority_fee
                tx.maxPriorityFeePerGas = max_priority_fee

    async def _set_nonce(self, tx: TransactionDTO, from_address: str) -> None:
        nonce = await self.gateway.get_nonce(from_address)
        tx.nonce = nonce

    async def _set_gas(
        self, tx: TransactionDTO, from_address: str, gas_multiplier: float = 1.0
    ) -> None:
        tx_dict = tx.to_dict()
        tx_dict["from"] = from_address

        estimated_gas = await self.gateway.estimate_gas(tx_dict)
        multiplied_gas = int(estimated_gas * gas_multiplier)
        tx.gas = multiplied_gas
