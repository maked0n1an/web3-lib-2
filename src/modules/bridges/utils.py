from eth_abi import abi

from src.core.consts import ADDR_64_LENGTH, ADDR_PREFIX


class LayerZeroHandler:
    @staticmethod
    def encode_adapter_params(version: int, extra_gas: int) -> str:
        """Кодирует adapterParams для LayerZero V1 (uint16 + uint64)."""
        encoded = abi.encode(["uint16", "uint64"], [version, extra_gas])
        return ADDR_PREFIX + encoded[30:].hex()

    @staticmethod
    def to_bytes32_address(address: str):
        """Приводит EVM адрес (20 байт) к формату bytes32 (padded 64 hex chars)."""
        clean_addr = address.lower().removeprefix(ADDR_PREFIX)
        return ADDR_PREFIX + clean_addr.zfill(ADDR_64_LENGTH)
