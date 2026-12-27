from typing import Any, Final, NewType

from src.core.utils import BASE_DIR, load_json

HexStr = NewType("HexStr", str)
PrivateKey = NewType("PrivateKey", bytes)
ABI = list[dict[str, Any]]

ADDR_PREFIX: Final = "0x"
ADDR_64_LENGTH: Final = 64
NULL_HEX: Final = HexStr("0x" + "00" * 32)
ZERO_ADDRESS: Final = HexStr("0x" + "00" * 20)
INFINITY_INT: Final = 2**256 - 1
INFINITY_STr: Final = HexStr(hex(2**256 - 1))

ERC_20_ABI: ABI = load_json(
    BASE_DIR / "src" / "data" / "abis" / "tokens" / "ERC20.json"
)
