from dataclasses import dataclass


@dataclass
class Proxy:
    url: str

    @classmethod
    def from_params(
        cls,
        host: str,
        port: int,
        username: str | None = None,
        password: str | None = None,
    ) -> "Proxy":
        if username and password:
            url = f"http://{username}:{password}@{host}:{port}"
        else:
            url = f"http://{host}:{port}"
        return cls(url=url)
