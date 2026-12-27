from dataclasses import dataclass

from src.core.consts import PrivateKey


@dataclass
class Account:
    account_id: int
    address: str
    private_key: PrivateKey
