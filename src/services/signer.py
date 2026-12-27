from eth_account import Account as EthAccount
from eth_account.signers.local import LocalAccount

from src.domain.models.account import Account
from src.domain.models.transaction import TransactionDTO


class EthSignerService:
    def sign_transaction(
        self,
        account: Account,
        transaction: TransactionDTO,
    ) -> bytes:
        local_account: LocalAccount = EthAccount.from_key(account.private_key)
        tx_dict = transaction.to_dict()
        signed = local_account.sign_transaction(tx_dict)
        return signed.raw_transaction
