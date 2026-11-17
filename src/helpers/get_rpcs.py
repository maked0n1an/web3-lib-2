from src.consts import NetworkName
from user_data._inputs.settings._global import ANKR_API_KEY
from user_data._inputs.settings.rpcs import PUBLIC_RPCS


def get_all_rpcs(
    network_name: NetworkName, rpc_dict: dict[NetworkName, list[str]] = PUBLIC_RPCS
) -> list[str]:
    public_rpcs = rpc_dict[network_name]
    for rpc in public_rpcs:
        if "rpc.ankr.com" in rpc and ANKR_API_KEY:
            rpc = f"{rpc}/{ANKR_API_KEY}"

    return public_rpcs
