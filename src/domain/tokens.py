from collections.abc import Iterator
from typing import Any, Final, Literal

from pydantic import BaseModel, ValidationError

from src.core.consts import ABI, ERC_20_ABI
from src.core.enums import NetworkName, TokenSymbol
from src.core.utils import BASE_DIR, load_file_tree
from src.domain.models.contract import TokenContract

DATA_DIR: Final = BASE_DIR / "src" / "data"
TOKENS_ABIS_DIR: Final = BASE_DIR / "src" / "data" / "abis" / "tokens"
TOKENS_DATA_DIR: Final = BASE_DIR / "src" / "data" / "token_data"


class TokenRegistry:
    def __init__(self) -> None:
        self._by_key: dict[tuple[NetworkName, TokenSymbol], TokenContract] = {}

    def register(
        self, network_name: NetworkName, deployment: TokenContract
    ) -> TokenContract:
        key = (network_name, deployment.symbol)
        if key in self._by_key:
            raise ValueError(
                f"Already registered: {deployment.symbol} on {network_name}"
            )
        self._by_key[key] = deployment
        return deployment

    def get(self, network: NetworkName, symbol: TokenSymbol) -> TokenContract:
        try:
            return self._by_key[(network, symbol)]
        except KeyError:
            raise KeyError(f"{symbol} is not registered on {network} network") from None

    def on_network(self, network: NetworkName) -> tuple[TokenContract, ...]:
        return tuple(v for k, v in self._by_key.items() if k[0] == network)

    def networks_for(self, symbol: TokenSymbol) -> tuple[NetworkName, ...]:
        return tuple(k[0] for k in self._by_key if k[1] == symbol)

    def __iter__(self) -> Iterator["TokenContract"]:
        return iter(self._by_key.values())

    def __contains__(self, key: tuple[NetworkName, TokenSymbol]) -> bool:
        return key in self._by_key


class RawTokenDeploymentInfo(BaseModel):
    address: str
    name: str | None = None
    decimals: Literal[6, 8, 9, 18] | None = None
    abi_file_name: TokenSymbol | None = None


RawTokenDeployment = dict[TokenSymbol, dict[str, Any]]


def load_registry() -> TokenRegistry:
    registry = TokenRegistry()
    token_abis_map: dict[str, ABI] = load_file_tree(TOKENS_ABIS_DIR)
    network_data_map: dict[str, RawTokenDeployment] = load_file_tree(TOKENS_DATA_DIR)

    for network_name, data_map in network_data_map.items():
        try:
            network_name = NetworkName(network_name)
        except ValueError:
            raise FileExistsError(
                f"This '{network_name}.json' doesn't correspond to any actual "
                f"network name. Please, correct the file name to parse it valid."
            )

        for symbol, raw_data in data_map.items():
            try:
                symbol = TokenSymbol(symbol)
                deployment_info = RawTokenDeploymentInfo.model_validate(raw_data)
            except ValidationError as e:
                raise ValueError(
                    f"Some invalid data in '{network_name}.json' {symbol.value!r} token: {e}"
                )

            if deployment_info.abi_file_name:
                contract_abi = token_abis_map[deployment_info.abi_file_name.value]
            else:
                contract_abi = ERC_20_ABI

            deployment = TokenContract(
                symbol=symbol,
                decimals=deployment_info.decimals or 18,
                name=symbol.value,
                address=deployment_info.address,
                abi=contract_abi,
            )
            registry.register(network_name, deployment)

    return registry


TOKENS = load_registry()
