import random
from asyncio import sleep

from src.core.enums import TokenSymbol
from src.core.logger import Logger
from src.domain.interfaces import (
    BaseModule,
    ICrossChainSwapper,
    ITokenService,
)
from src.domain.models.network import Network
from src.domain.models.swap import CrossSwapParams, SwapReturnDTO
from src.infrastructure.gateways.eth import EthGateway
from src.modules.bridges.stargate.consts import StargateData
from src.modules.bridges.stargate.handlers import (
    IStargateHandler,
    StableBridgeHandler,
    StgBridgeHandler,
)
from src.services.executor import TransactionExecutor


class StargateModule(BaseModule, ICrossChainSwapper):
    def __init__(
        self,
        gateway: EthGateway,
        executor: TransactionExecutor,
        token_service: ITokenService,
        network: Network,
        logger: Logger,
    ):
        super().__init__(
            gateway=gateway,
            executor=executor,
            token_service=token_service,
            network=network,
            logger=logger,
        )

        self._settings = StargateData.get_network_settings(network=self.network.name)
        self._handlers: dict[TokenSymbol, IStargateHandler] = {
            TokenSymbol.STG: StgBridgeHandler(self._gateway, self._settings),
            TokenSymbol.USDC: StableBridgeHandler(self._gateway, self._settings),
        }

    def _resolve_handler(self, symbol: TokenSymbol) -> IStargateHandler:
        handler = self._handlers[symbol]
        # if not handler:
        #     return PoolBridgeHandler(self._gateway, self._settings)
        return handler

    async def cross_chain_swap(self, params: CrossSwapParams) -> SwapReturnDTO:
        await self._token_service.ensure_sufficient_balance(ctx=params)

        handler = self._resolve_handler(symbol=params.token_in.symbol)
        payload = await handler.prepare_calldata(params)

        approve_tx = await self._token_service.check_and_set_allowance(
            contract=params.token_in,
            owner_address=params.account.address,
            spender_address=payload.call.address,
            amount=params.amount_in,
        )
        swap_tx = self._gateway.build_transaction(payload.call)

        tx_pair = (approve_tx, swap_tx) if approve_tx else (swap_tx,)
        # to check if we have enough native gas to complete approve + action
        await self._executor.ensure_sufficient_gas_for_batch(
            account=params.account,
            tx_pair=tx_pair,
            gas_multiplier=params.gas_multiplier,
        )

        if approve_tx:
            # make approve
            await self._executor.execute(params.account, approve_tx)
            self.logger.log_approval(
                network=self.network,
                token=params.token_in,
                amount=params.amount_in,
                account_id=params.account.account_id,
            )
            await sleep(random.uniform(*params.approve_sleep))

        # make action
        tx_hash = await self._executor.execute(params.account, swap_tx)

        self.logger.log_crosschain_swap(
            src_network=self.network,
            dst_network=params.dst_network,
            token_in=params.token_in,
            token_out=params.token_out,
            amount_in=params.amount_in,
            amount_out=payload.min_amount_out,
            tx_hash=tx_hash,
            protocol="Stargate",
        )

        return SwapReturnDTO(
            tx_hash=tx_hash,
            amount_in=params.amount_in,
            min_amount_out=payload.min_amount_out,
        )
