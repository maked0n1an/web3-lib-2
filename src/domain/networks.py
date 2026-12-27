from collections.abc import Iterator

from eth_typing import ChainId

from src.core.enums import NetworkName, TokenSymbol, TxType
from src.core.exceptions import NetworkNotAdded
from src.domain.models.network import Network

N, S, Legacy = NetworkName, TokenSymbol, TxType.LEGACY


class NetworkRegistry:
    def __init__(self):
        self._by_key: dict[NetworkName, Network] = {}

    def register(self, network: Network) -> "Network":
        if network.name in self._by_key:
            raise ValueError(f"Already registered: {network.name}")
        self._by_key[network.name] = network
        return network

    def get(self, name: NetworkName) -> "Network":
        try:
            return self._by_key[name]
        except KeyError:
            raise NetworkNotAdded(
                f"The network {name!r} has not been added to registry"
            )

    def evm_networks(self) -> tuple[Network, ...]:
        return tuple(n for n in self)

    def mainnets(self) -> tuple[Network, ...]:
        return tuple(n for n in self if not n.is_testnet)

    def testnets(self) -> tuple[Network, ...]:
        return tuple(n for n in self if n.is_testnet)

    def __iter__(self) -> Iterator["Network"]:
        return iter(self._by_key.values())


NETWORKS = NetworkRegistry()


class Networks:
    """Attribute-style access, so `Networks.Ethereum` call sites keep working."""

    # region Mainnets
    Ethereum = NETWORKS.register(
        Network(
            name=N.ETHEREUM,
            chain_id=ChainId.ETH,
            explorer_url="https://etherscan.io",
            rpc_urls=[],
        )
    )
    Arbitrum = NETWORKS.register(
        Network(
            name=N.ARBITRUM,
            chain_id=ChainId.ARB1,
            explorer_url="https://arbiscan.io",
            rpc_urls=[],
        )
    )
    Arbitrum_Nova = NETWORKS.register(
        Network(
            name=N.ARBITRUM_NOVA,
            chain_id=ChainId.ARB_NOVA,
            explorer_url="https://nova.arbiscan.io",
            rpc_urls=[],
        )
    )
    Avalanche = NETWORKS.register(
        Network(
            name=N.AVALANCHE,
            chain_id=ChainId.AVAX,
            explorer_url="https://snowtrace.io",
            rpc_urls=[],
            coin_symbol=S.AVAX,
        )
    )
    Base = NETWORKS.register(
        Network(
            name=N.BASE,
            chain_id=ChainId.BASE,
            explorer_url="https://basescan.org",
            rpc_urls=[],
            tx_type=Legacy,
        )
    )
    BSC = NETWORKS.register(
        Network(
            name=N.BSC,
            chain_id=ChainId.BNB,
            explorer_url="https://bscscan.com",
            rpc_urls=[],
            tx_type=Legacy,
            coin_symbol=S.BNB,
        )
    )
    Celo = NETWORKS.register(
        Network(
            name=N.CELO,
            chain_id=ChainId.CELO,
            explorer_url="https://celoscan.io",
            tx_type=Legacy,
            rpc_urls=[],
            coin_symbol=S.CELO,
        )
    )
    Core = NETWORKS.register(
        Network(
            name=N.CORE,
            chain_id=ChainId.CORE,
            explorer_url="https://scan.coredao.org",
            tx_type=Legacy,
            rpc_urls=[],
            coin_symbol=S.CORE,
        )
    )
    Fantom = NETWORKS.register(
        Network(
            name=N.FANTOM,
            chain_id=ChainId.FTM,
            explorer_url="https://ftmscan.com",
            tx_type=Legacy,
            rpc_urls=[],
            coin_symbol=S.FTM,
        )
    )
    Gnosis = NETWORKS.register(
        Network(
            name=N.GNOSIS,
            chain_id=ChainId.GNO,
            explorer_url="https://gnosisscan.io",
            rpc_urls=[],
            coin_symbol=S.XDAI,
        )
    )
    Kava = NETWORKS.register(
        Network(
            name=N.KAVA,
            chain_id=ChainId.KAVA,
            explorer_url="https://kavascan.com",
            rpc_urls=[],
            coin_symbol=S.KAVA,
        )
    )
    opBNB = NETWORKS.register(
        Network(
            name=N.OP_BNB,
            chain_id=ChainId.OBNB,
            explorer_url="https://mainnet.opbnbscan.com",
            tx_type=Legacy,
            rpc_urls=[],
            coin_symbol=S.BNB,
        )
    )
    Optimism = NETWORKS.register(
        Network(
            name=N.OPTIMISM,
            chain_id=ChainId.OP,
            explorer_url="https://optimistic.etherscan.io",
            rpc_urls=[],
        )
    )
    Polygon = NETWORKS.register(
        Network(
            name=N.POLYGON,
            chain_id=ChainId.MATIC,
            explorer_url="https://polygonscan.com",
            rpc_urls=[],
            coin_symbol=S.POL,
        )
    )
    zkSync_Era = NETWORKS.register(
        Network(
            name=N.ZKSYNC_ERA,
            chain_id=ChainId.ZKSYNC,
            explorer_url="https://explorer.zksync.io",
            rpc_urls=[],
        )
    )

    # region Testnets

    Eth_Sepolia = NETWORKS.register(
        Network(
            name=N.ETH_SEPOLIA,
            chain_id=ChainId.SEP,
            explorer_url="https://sepolia.etherscan.io",
            is_testnet=True,
            rpc_urls=[],
        )
    )

    Eth_Holesky = NETWORKS.register(
        Network(
            name=N.ETH_HOLESKY,
            chain_id=ChainId.HOLESKY,
            explorer_url="https://holesky.etherscan.io",
            is_testnet=True,
            rpc_urls=[],
        )
    )
