from collections.abc import Mapping
from enum import IntEnum, StrEnum
from pathlib import Path
from typing import ClassVar, Final

from src.core.consts import ABI, BASE_DIR
from src.core.enums import NetworkName, TokenSymbol
from src.core.exceptions import NetworkNotAdded, ObsoleteApi
from src.core.utils import load_json
from src.domain.models.contract import Contract
from src.domain.tokens import TOKENS
from src.modules.bridges.stargate.dtos import NetworkSettings


class StargateABIs:
    _TOKENS_ABI_FOLDER: Final = BASE_DIR / "src" / "data" / "abis" / "tokens"
    _MODULE_ABI_FOLDER: Final = BASE_DIR / "src" / "data" / "abis" / "modules"

    POOL_V2_ABI: Final = _MODULE_ABI_FOLDER / "stargate_pool_v2.json"
    ROUTER_ABI: Final = _MODULE_ABI_FOLDER / "stargate_router.json"

    USDV_ABI: Final = _TOKENS_ABI_FOLDER / "USDV.json"
    STG_ABI: Final = _TOKENS_ABI_FOLDER / "STG.json"

    @classmethod
    def load_abi(cls, path: Path) -> ABI:
        return load_json(path)


class BridgeType(StrEnum):
    FAST = "0x"  # bridge by 'taxi' type
    ECONOMY = "0x01"  # bridge by 'bus' type


class StargateVersion(IntEnum):
    V1 = 1
    V2 = 2


UNIVERSAL_USDV_TOKEN: Final = TOKENS.get(NetworkName.ETHEREUM, TokenSymbol.USDV)

STG_TOKEN_ETHEREUM: Final = TOKENS.get(NetworkName.ETHEREUM, TokenSymbol.STG)
STG_TOKEN_ARBITRUM = TOKENS.get(NetworkName.ARBITRUM, TokenSymbol.STG)
STG_TOKEN_AVALANCHE = TOKENS.get(NetworkName.AVALANCHE, TokenSymbol.STG)
STG_TOKEN_POLYGON = TOKENS.get(NetworkName.POLYGON, TokenSymbol.STG)
STG_TOKEN_BSC = TOKENS.get(NetworkName.BSC, TokenSymbol.STG)
STG_TOKEN_BASE = TOKENS.get(NetworkName.BASE, TokenSymbol.STG)
STG_TOKEN_OPTIMISM = TOKENS.get(NetworkName.OPTIMISM, TokenSymbol.STG)


N, T = NetworkName, TokenSymbol


class StargateData:
    ARB_ROUTER: ClassVar[Contract] = Contract(
        name="Stargate: Router",
        address="0x53Bf833A5d6c4ddA888F69c22C88C9f356a41614",
        abi=StargateABIs.load_abi(StargateABIs.POOL_V2_ABI),
    )

    V2: Mapping[NetworkName, NetworkSettings] = {
        NetworkName.ARBITRUM: NetworkSettings(
            lz_chain_id=30110,
            router=ARB_ROUTER,
            pools={
                TokenSymbol.ETH: Contract(
                    name="Stargate: Pool Native",
                    address="0xA45B5130f36CDcA45667738e2a258AB09f4A5f7F",
                    abi=StargateABIs.load_abi(StargateABIs.POOL_V2_ABI),
                ),
                TokenSymbol.USDT: Contract(
                    name="Stargate: Pool USDT",
                    address="0xcE8CcA271Ebc0533920C83d39F417ED6A0abB7D0",
                    abi=StargateABIs.load_abi(StargateABIs.POOL_V2_ABI),
                ),
                TokenSymbol.USDC_E: ARB_ROUTER,
                TokenSymbol.STG: STG_TOKEN_ARBITRUM,
                TokenSymbol.USDV: UNIVERSAL_USDV_TOKEN,
            },
        ),
        NetworkName.AVALANCHE: NetworkSettings(
            lz_chain_id=30103,
            router=Contract(
                name="Stargate: Router",
                address="0x45A01E4e04F14f7A4a6702c74187c5F6222033cd",
                abi=StargateABIs.load_abi(StargateABIs.ROUTER_ABI),
            ),
            pools={
                TokenSymbol.USDT: Contract(
                    name="Stargate: Pool USDT",
                    address="0x12dC9256Acc9895B076f6638D628382881e62CeE",
                    abi=StargateABIs.load_abi(StargateABIs.POOL_V2_ABI),
                ),
                TokenSymbol.USDC: Contract(
                    name="Stargate: Pool USDC",
                    address="0x5634c4a5FEd09819E3c46D86A965Dd9447d86e47",
                    abi=StargateABIs.load_abi(StargateABIs.POOL_V2_ABI),
                ),
                TokenSymbol.USDC_E: ARB_ROUTER,
                TokenSymbol.STG: STG_TOKEN_AVALANCHE,
                TokenSymbol.USDV: UNIVERSAL_USDV_TOKEN,
            },
        ),
        NetworkName.BASE: NetworkSettings(
            lz_chain_id=30184,
            router=Contract(
                name="Stargate: Router",
                address="0x45A01E4e04F14f7A4a6702c74187c5F6222033cd",
                abi=StargateABIs.load_abi(StargateABIs.ROUTER_ABI),
            ),
            pools={
                TokenSymbol.ETH: Contract(
                    name="Stargate: Router ETH",
                    address="0x50B6EbC2103BFEc165949CC946d739d5650d7ae4",
                    abi=StargateABIs.load_abi(StargateABIs.POOL_V2_ABI),
                ),
                TokenSymbol.STG: STG_TOKEN_BASE,
                TokenSymbol.USDV: UNIVERSAL_USDV_TOKEN,
            },
        ),
        NetworkName.BSC: NetworkSettings(
            lz_chain_id=30102,
            router=Contract(
                name="Stargate: Router",
                address="0x4a364f8c717cAAD9A442737Eb7b8A55cc6cf18D8",
                abi=StargateABIs.load_abi(StargateABIs.ROUTER_ABI),
            ),
            pools={
                TokenSymbol.USDT: Contract(
                    name="Stargate: Pool USDT V1",
                    address="0x138EB30f73BC423c6455C53df6D89CB01d9eBc63",
                    abi=StargateABIs.load_abi(StargateABIs.POOL_V2_ABI),
                ),
                TokenSymbol.STG: STG_TOKEN_BSC,
                TokenSymbol.USDV: UNIVERSAL_USDV_TOKEN,
            },
        ),
        # NetworkName.CELO: NetworkSettings(
        #     lz_chain_id=30125,
        #     router_address="0xA45B5130f36CDcA45667738e2a258AB09f4A5f7F",
        #     pools={},
        # ),
        # NetworkName.CORE: NetworkSettings(
        #     lz_chain_id=30153,
        #     router_address="0xA45B5130f36CDcA45667738e2a258AB09f4A5f7F",
        #     pools={},
        # ),
        # NetworkName.GNOSIS: NetworkSettings(
        #     lz_chain_id=30145,
        #     router_address="0xA45B5130f36CDcA45667738e2a258AB09f4A5f7F",
        #     pools={},
        # ),
        NetworkName.OPTIMISM: NetworkSettings(
            lz_chain_id=30111,
            router=Contract(
                name="Stargate: Router",
                address="0x4a364f8c717cAAD9A442737Eb7b8A55cc6cf18D8",
                abi=StargateABIs.load_abi(StargateABIs.ROUTER_ABI),
            ),
            pools={
                TokenSymbol.ETH: Contract(
                    name="Stargate: Pool Native",
                    address="0xe8CDF27AcD73a434D661C84887215F7598e7d0d3",
                    abi=StargateABIs.load_abi(StargateABIs.POOL_V2_ABI),
                ),
                TokenSymbol.USDT: Contract(
                    name="Stargate: Pool USDT V1",
                    address="0x19cFCE47eD54a88614648DC3f19A5980097007dD",
                    abi=StargateABIs.load_abi(StargateABIs.POOL_V2_ABI),
                ),
                TokenSymbol.USDC: Contract(
                    name="Stargate: Pool USDC",
                    address="0xcE8CcA271Ebc0533920C83d39F417ED6A0abB7D0",
                    abi=StargateABIs.load_abi(StargateABIs.POOL_V2_ABI),
                ),
                TokenSymbol.STG: STG_TOKEN_OPTIMISM,
                TokenSymbol.USDV: UNIVERSAL_USDV_TOKEN,
            },
        ),
        NetworkName.POLYGON: NetworkSettings(
            lz_chain_id=30109,
            router=Contract(
                name="Stargate: Router",
                address="0x4a364f8c717cAAD9A442737Eb7b8A55cc6cf18D8",
                abi=StargateABIs.load_abi(StargateABIs.ROUTER_ABI),
            ),
            pools={
                TokenSymbol.USDT: Contract(
                    name="Stargate: Pool USDT",
                    address="0xd47b03ee6d86Cf251ee7860FB2ACf9f91B9fD4d7",
                    abi=StargateABIs.load_abi(StargateABIs.POOL_V2_ABI),
                ),
                TokenSymbol.USDC: Contract(
                    name="Stargate: Pool USDC",
                    address="0x9Aa02D4Fae7F58b8E8f34c66E756cC734DAc7fe4",
                    abi=StargateABIs.load_abi(StargateABIs.POOL_V2_ABI),
                ),
                TokenSymbol.STG: STG_TOKEN_POLYGON,
                TokenSymbol.USDV: UNIVERSAL_USDV_TOKEN,
            },
        ),
    }

    @classmethod
    def get_network_settings(
        cls, network: NetworkName, version: StargateVersion = StargateVersion.V2
    ) -> NetworkSettings:
        if version == StargateVersion.V1:
            raise ObsoleteApi(
                "Currently Stargate V1 is not supported at all. Change the version to V2"
            )
        registry = cls.V2
        settings = registry.get(network)
        if not settings:
            raise NetworkNotAdded(
                f"Stargate {version.value} is not configured for {network.name}"
            )
        return settings
