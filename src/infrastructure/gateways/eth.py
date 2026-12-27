from collections.abc import Sequence
from logging import Logger
from typing import Any

from hexbytes import HexBytes
from web3 import AsyncHTTPProvider, AsyncWeb3
from web3.eth import AsyncEth
from web3.exceptions import Web3Exception
from web3.types import TxParams

from src.core.consts import ABI
from src.core.enums import TxType
from src.core.exceptions import RPCConnectionError
from src.domain.models.network import Network
from src.domain.models.proxy import Proxy
from src.domain.models.transaction import (
    CallDTO,
    EIP1559TransactionDTO,
    LegacyTransactionDTO,
    TransactionDTO,
)
from src.infrastructure.gateways.utils import (
    normalize_evm_arg,
    retry_on_network_error,
    walk_and_transform,
)
from src.infrastructure.rpc import RPCFailoverManager


class EthGateway:
    _REQUIRED_ESTIMATE_KEYS: frozenset[str] = frozenset(
        {
            "chainId",
            "data",
            "from",
            "nonce",
            "to",
            "value",
        }
    )

    def __init__(
        self,
        network: Network,
        logger: Logger,
        proxy: Proxy | None = None,
        max_retries: int = 3,
    ) -> None:
        self.network = network
        self.logger = logger

        self.max_retries = max_retries
        self._proxy = proxy
        self._rpc_manager = RPCFailoverManager(rpc_urls=network.rpc_urls, logger=logger)
        self._init_eth_client(rpc_url=self._rpc_manager.node_url)

    @retry_on_network_error
    async def broadcast_transaction(self, signed_tx: bytes) -> str:
        tx_hash = await self._eth.send_raw_transaction(signed_tx)
        return self._eth.w3.to_hex(primitive=tx_hash)

    @retry_on_network_error
    async def get_balance(self, address: str) -> int:
        """
        Returns the native balance of provided address

        Args:
            - `address` (str) The account address.

        Returns:
            - `Wei`: The current balance
        """
        checksum_addr = self._eth.w3.to_checksum_address(value=address)
        return await self._eth.get_balance(account=checksum_addr)

    @retry_on_network_error
    async def estimate_gas(self, tx_dict: dict[str, Any]) -> int:
        """
        Args:
            - `tx_dict` (dict[str, Any]) The provided tx dict.

        Returns:
            - `int`: gas units
        """

        missing_keys = self._REQUIRED_ESTIMATE_KEYS - tx_dict.keys()
        if missing_keys:
            raise ValueError(
                f"Missing required keys for estimate_gas: {', '.join(sorted(missing_keys))}"
            )
        clean_args = self._clean_args(tx_dict)
        return await self._eth.estimate_gas(transaction=TxParams(**clean_args))

    @retry_on_network_error
    async def is_tx_confirmed(
        self, tx_hash: str, timeout: float = 60, poll_latency: float = 0.1
    ) -> bool:
        tx_receipt = await self._eth.wait_for_transaction_receipt(
            transaction_hash=HexBytes(val=tx_hash),
            timeout=timeout,
            poll_latency=poll_latency,
        )
        return bool(tx_receipt["status"])

    @retry_on_network_error
    async def get_nonce(self, address: str) -> int:
        checksum_addr = self._eth.w3.to_checksum_address(value=address)
        return await self._eth.get_transaction_count(account=checksum_addr)

    @retry_on_network_error
    async def get_gas_price(self) -> int:
        """
        For Type 0 tx params

        Args:
            -

        Returns:
            - `Wei`: The current gas_price
        """
        return await self._eth.gas_price

    @retry_on_network_error
    async def get_max_priority_fee(self) -> int:
        """
        For Type 2 tx params
        """
        return await self._eth.max_priority_fee

    @retry_on_network_error
    async def get_base_fee(self, gas_multiplier: float = 1.0) -> int:
        """
        For Type 2 tx params
        """
        last_block = await self._eth.get_block(block_identifier="latest")
        base_fee_per_gas = last_block.get("baseFeePerGas")

        if not base_fee_per_gas:
            raise Web3Exception("No base fee per gas")

        return int(base_fee_per_gas * gas_multiplier)

    async def read_contract(
        self,
        address: str,
        function_name: str,
        abi: ABI,
        args: Sequence[Any] | None = None,
    ) -> Any:
        if args is None:
            args = []
        else:
            args = self._clean_args(args)

        try:
            checksum_addr = self._eth.w3.to_checksum_address(value=address)
            w3_contract = self._eth.contract(address=checksum_addr, abi=abi)
            contract_func = w3_contract.functions[function_name]

            return await contract_func(*args).call()  # type: ignore
        except Web3Exception as e:
            raise RPCConnectionError(
                f"Contract read error ({function_name!r}) on {self.network.name!r}: {e}"
            )

    def build_transaction(self, call: CallDTO) -> TransactionDTO:
        clean_args = self._clean_args(args=call.args)
        contract_address = self._eth.w3.to_checksum_address(value=call.address)

        contract = self._eth.contract(address=contract_address, abi=call.abi)
        tx_data = contract.encode_abi(call.function_name, args=clean_args)

        if self.network.tx_type == TxType.LEGACY:
            return LegacyTransactionDTO(
                to=contract_address,
                data=tx_data,
                value=call.value,
                chainId=self.network.chain_id,
            )
        else:
            return EIP1559TransactionDTO(
                to=contract_address,
                data=tx_data,
                value=call.value,
                chainId=self.network.chain_id,
            )

    def rotate_rpc(self, error: Exception, curr_attempt: int) -> str:
        new_node_url = self._rpc_manager.change_url(
            failed_url=self._rpc_manager.node_url, error=error
        )

        self.logger.warning(
            f"Network {self.network.name!r}: Switched RPC to {new_node_url}"
            f"(Attempt {curr_attempt + 1}/{self.max_retries})"
        )
        self._init_eth_client(new_node_url)
        return new_node_url

    def _init_eth_client(self, rpc_url: str) -> None:
        request_kwargs = {}
        if self._proxy:
            request_kwargs = {"proxy": self._proxy.url}

        w3 = AsyncWeb3(
            provider=AsyncHTTPProvider(
                endpoint_uri=rpc_url, request_kwargs=request_kwargs
            ),
            modules={"eth": (AsyncEth,)},
        )
        self._eth = AsyncEth(w3)

    def _clean_args(
        self,
        args: Sequence[Any] | dict[str, Any] | str,
    ):
        return walk_and_transform(data=args, transform_fn=normalize_evm_arg)
