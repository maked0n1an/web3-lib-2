from enum import Enum, IntEnum, StrEnum, unique


@unique
class TxType(IntEnum):
    LEGACY = 0
    EIP1559 = 2


@unique
class TokenSymbol(Enum):
    ETH = "ETH"

    ARB = "ARB"
    AVAX = "AVAX"
    BNB = "BNB"
    BTC_B = "BTC_B"
    BUSD = "BUSD"
    CELO = "CELO"
    CORE = "CORE"
    DAI = "DAI"
    FRAX = "FRAX"
    FTM = "FTM"
    GETH = "GETH"
    GETH_LZ = "GETH.lz"
    HECO = "HECO"
    KAVA = "KAVA"
    POL = "POL"
    STG = "STG"
    USDT = "USDT"
    USDC = "USDC"
    USDC_E = "USDC.e"
    USDV = "USDV"
    WBTC = "WBTC"
    WCORE = "WCORE"
    WETH = "WETH"
    XDAI = "xDAI"
    ZRO = "ZRO"
    SPACE = "SPACE"
    STRK = "STRK"


@unique
class NetworkName(StrEnum):
    ETHEREUM = "Ethereum"
    ARBITRUM = "Arbitrum"
    ARBITRUM_NOVA = "Arbitrum Nova"
    AVALANCHE = "Avalanche C-Chain"
    BASE = "Base"
    BSC = "BSC"
    CELO = "Celo"
    CORE = "Core"
    FANTOM = "Fantom"
    GNOSIS = "Gnosis"
    KAVA = "Kava"
    MANTLE = "Mantle"
    MOONBEAM = "Moonbeam"
    OP_BNB = "opBNB"
    OPTIMISM = "Optimism"
    POLYGON = "Polygon"
    STARKNET = "Starknet"
    ZKSYNC_ERA = "zkSync Era"

    # Testnets
    ETH_SEPOLIA = "Ethereum Sepolia"
    ETH_HOLESKY = "Ethereum Holesky"
