class InsufficientFundsError(Exception):
    pass


class RPCConnectionError(Exception):
    pass


class InvalidProxyError(Exception):
    pass


class TransactionException(Exception):
    pass


class NetworkNotAdded(Exception):
    pass


class ObsoleteApi(Exception):
    pass


class RouteNotImplemented(Exception):
    pass
