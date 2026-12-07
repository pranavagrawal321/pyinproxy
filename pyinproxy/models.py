from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class Proxy:
    ip: str
    port: int | None = None
    protocol: str | list[str] = "http"
    country: str | None = None
    country_code: str | None = None
    state: str | None = None
    state_code: str | None = None
    city: str | None = None
    region: str | None = None
    continent: str | None = None
    timezone: str | None = None
    isp: str | None = None
    organization: str | None = None
    asn: int | None = None
    anonymity: str | None = None
    latency: float | None = None
    source: str | None = None
    continent_code: str | None = None
    pincode: str | None = None
    google: bool | None = None

    @property
    def proxy(self) -> str:
        protocol = self.protocol or "http"

        if isinstance(protocol, list):
            protocol = protocol[0] if protocol else "http"

        protocol = str(protocol).lower()
        ip = str(self.ip).strip()

        if ":" in ip and not ip.startswith("["):
            ip = f"[{ip}]"

        if self.port is None:
            return f"{protocol}://{ip}"

        return f"{protocol}://{ip}:{self.port}"

    def __str__(self) -> str:
        return self.proxy

    def __repr__(self) -> str:
        return self.proxy

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["proxy"] = self.proxy
        return data
