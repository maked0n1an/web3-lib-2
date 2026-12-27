from typing import Literal, NamedTuple, Protocol

from src.core.consts import ADDR_PREFIX, ZERO_ADDRESS, HexStr
from src.core.exceptions import RouteNotImplemented
from src.domain.models.swap import CrossSwapParams
from src.domain.models.transaction import CallDTO
from src.infrastructure.gateways.eth import EthGateway
from src.modules.bridges.stargate.consts import BridgeType, StargateData
from src.modules.bridges.stargate.dtos import (
    BridgePayload,
    NetworkSettings,
)
from src.modules.bridges.utils import LayerZeroHandler


class IStargateHandler(Protocol):
    async def prepare_calldata(self, params: CrossSwapParams) -> BridgePayload: ...


class StableBridgeHandler(IStargateHandler):
    def __init__(self, gateway: EthGateway, settings: NetworkSettings):
        self._gateway = gateway
        self._settings = settings

    async def prepare_calldata(self, params: CrossSwapParams) -> BridgePayload:
        src_router = self._settings.router
        if not src_router:
            raise RouteNotImplemented()

        dst_settings = StargateData.get_network_settings(params.dst_network.name)

        min_amount_out = int(params.amount_in * (1 - params.slippage / 100))
        bytes32_account = LayerZeroHandler.to_bytes32_address(params.account.address)
        recipient = params.recipient or params.account.address
        off_cmd = (
            params.bridge_type.value if params.bridge_type else BridgeType.FAST.value
        )
        InnerParams = NamedTuple(  # noqa: UP014
            "InnerParams",
            [
                ("dstEid", int),
                ("to", str),
                ("amountLD", int),
                ("minAmountLD", int),
                ("extraOptions", ADDR_PREFIX),
                ("composeMsg", ADDR_PREFIX),
                ("oftCmd", str),
            ],
        )
        EstimateParams = NamedTuple(  # noqa: UP014
            "EstimateParams", [("sendParam", InnerParams), ("payInLzToken", bool)]
        )

        send_params = InnerParams(
            dstEid=dst_settings.lz_chain_id,
            to=bytes32_account,
            amountLD=params.amount_in,
            minAmountLD=min_amount_out,
            extraOptions=ADDR_PREFIX,
            composeMsg=ADDR_PREFIX,
            oftCmd=off_cmd,
        )

        (native_fee, _) = await self._gateway.read_contract(
            address=src_router.address,
            function_name="quoteSend",
            abi=src_router.abi,
            args=EstimateParams(
                sendParam=send_params,
                payInLzToken=False,
            ),
        )

        TxParams = NamedTuple(  # noqa: UP014
            "TxParams",
            [
                ("sendParams", InnerParams),
                ("fee", tuple[int, Literal[0]]),
                ("refundAddress", str),
            ],
        )

        call_value = int(native_fee * params.gas_multiplier)
        if params.token_in.is_coin:
            call_value += min_amount_out

        calldata = CallDTO(
            address=src_router.address,
            abi=src_router.abi,
            function_name="sendToken",
            args=TxParams(
                sendParams=send_params, fee=(native_fee, 0), refundAddress=recipient
            ),
            value=call_value,
        )
        return BridgePayload(call=calldata, min_amount_out=min_amount_out)


class StgBridgeHandler(IStargateHandler):
    def __init__(self, gateway: EthGateway, settings: NetworkSettings):
        self._gateway = gateway
        self._settings = settings

    async def prepare_calldata(self, params: CrossSwapParams) -> BridgePayload:
        src_router = self._settings.pools.get(params.token_in.symbol)
        if not src_router:
            raise RouteNotImplemented()

        dst_settings = StargateData.get_network_settings(params.dst_network.name)

        min_amount_out = int(params.amount_in * (1 - params.slippage / 100))
        adapter_params = LayerZeroHandler.encode_adapter_params(
            version=1, extra_gas=85000
        )
        EstimateParams = NamedTuple(  # noqa: UP014
            "EstimateParams",
            [("dstChainId", int), ("useZro", bool), ("txParameters", str)],
        )

        native_fee = await self._gateway.read_contract(
            address=src_router.address,
            function_name="estimateSendTokensFee",
            abi=src_router.abi,
            args=EstimateParams(
                dstChainId=dst_settings.lz_chain_id,
                useZro=False,
                txParameters=adapter_params,
            ),
        )

        TxParamsTuple = NamedTuple(  # noqa: UP014
            "TxParams",
            [
                ("dstChainId", int),
                ("to", str),
                ("qty", int),
                ("zroPaymentAddress", HexStr),
                ("adapterParams", str),
            ],
        )

        call_value = int(native_fee * params.gas_multiplier)
        if params.token_in.is_coin:
            call_value += min_amount_out

        call = CallDTO(
            address=src_router.address,
            abi=src_router.abi,
            function_name="send",
            args=TxParamsTuple(
                dstChainId=dst_settings.lz_chain_id,
                to=params.account.address,
                qty=params.amount_in,
                zroPaymentAddress=ZERO_ADDRESS,
                adapterParams=adapter_params,
            ),
            value=call_value,
        )
        return BridgePayload(call, min_amount_out)
