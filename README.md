# inproxy

A Python library to fetch free public proxies from multiple online sources, with support for filtering, concurrent fetching, and structured proxy data.

## Installation

```bash
python -m pip install pyinproxy
```

## Quick Start

```python
from pyinproxy import InProxy

proxy = InProxy()

proxies = proxy.fetch(count=10)

for item in proxies:
    print(item.proxy)
```

## Filtering Proxies

You can filter proxies using protocol, location, network, anonymity, and latency attributes.

```python
from pyinproxy import InProxy

proxy = InProxy()

proxies = proxy.fetch(
    count=10,
    country="India",
    country_code="IN",
    anonymity="elite",
    protocol=["socks", "http"],
)

for item in proxies:
    print(item.proxy)
```

Available filters:

| Parameter | Description |
|---|---|
| `count` | Number of proxies to fetch |
| `sites` | Specific proxy sources to use |
| `country` | Filter by country |
| `country_code` | Filter by country code |
| `state` | Filter by state |
| `state_code` | Filter by state code |
| `city` | Filter by city |
| `region` | Filter by region |
| `continent` | Filter by continent |
| `timezone` | Filter by timezone |
| `isp` | Filter by ISP |
| `organization` | Filter by organization |
| `protocol` | Filter by proxy protocol; accepts a string or list, and `socks` matches all SOCKS variants |
| `asn` | Filter by ASN |
| `anonymity` | Filter by anonymity level |
| `min_latency` | Minimum latency |
| `max_latency` | Maximum latency |

Note: Filtering depends on the metadata provided by each proxy source. Sources that do not provide a particular field cannot satisfy a filter on that field.

## Selecting Proxy Sources

By default, `inproxy` uses all configured sources.

You can specify individual sources using their names:

```python
from pyinproxy import InProxy

proxy = InProxy()

proxies = proxy.fetch(
    count=20,
    sites=["proxyscrape", "geonode", "iproyal"],
)

for item in proxies:
    print(item.proxy)
```

You can also provide multiple source names as a comma-separated string:

```python
proxies = proxy.fetch(
    count=20,
    sites="proxyscrape,geonode,iproyal",
)
```

## Working with Proxy Results

When `count=1`, `fetch` returns the proxy URL as a string if a proxy is found. For
other counts, it returns a list of structured results with proxy details and metadata.

```python
from pyinproxy import InProxy

proxy = InProxy()
proxies = proxy.fetch(count=5)

for item in proxies:
    print("Proxy:", item.proxy)
    print("IP:", item.ip)
    print("Port:", item.port)
    print("Protocol:", item.protocol)
    print("Country:", item.country)
    print("Country Code:", item.country_code)
    print("Anonymity:", item.anonymity)
    print("Latency:", item.latency)
    print()
```

### Proxy URL

The `.proxy` property returns the proxy in URL format:

```python
http://192.168.1.10:8080
```

The protocol and port are taken from the proxy data.
`Proxy.protocol` can be a string or a list of protocols. When it is a list, `.proxy` uses the first
protocol as the URL scheme, while `.protocol` and `to_dict()` retain the full list.

### Convert to Dictionary

Use `to_dict()` to convert a proxy object into a dictionary:

```python
proxies = proxy.fetch(count=5)

proxy_data = [item.to_dict() for item in proxies]

print(proxy_data)
```

Each dictionary includes the proxy fields and the formatted `proxy` URL.

### Proxy Validation URL

Each candidate proxy is checked with a request to `https://api.ipify.org?format=json` before it is
returned. Pass `url` to `fetch` to use a different reachable HTTP(S) endpoint:

```python
from pyinproxy import InProxy

proxy = InProxy()
proxies = proxy.fetch(
    count=10,
    url="https://httpbin.org/ip",
)
```

## Using Proxies with Requests

```python
from curl_cffi import requests
from pyinproxy import InProxy

proxy = InProxy()
proxy_url = proxy.fetch(count=1)

if proxy_url:
    response = requests.get(
        "https://httpbin.org/ip",
        proxies={
            "http": proxy_url,
            "https": proxy_url,
        },
        timeout=15,
    )

    print(response.text)
```

## Configuration

You can configure concurrent source workers, the timeout used for source requests and proxy checks,
and how long recently collected proxy URLs are skipped:

```python
from pyinproxy import InProxy

proxy = InProxy(
    source_workers=20,
    source_timeout=5,
    proxy_cache_ttl=600,
)

proxies = proxy.fetch(count=10)
```

| Parameter | Default | Description |
|---|---:|---|
| `source_workers` | `20` | Maximum number of concurrent source workers |
| `source_timeout` | `3` | Timeout in seconds for source requests and proxy connectivity checks |
| `proxy_cache_ttl` | `600` | Seconds to keep recently collected proxy URLs from being returned again by the same `InProxy` instance |

Set `proxy_cache_ttl` to `0` or a negative value to disable recent-proxy filtering. The cache is in memory and is not shared between `InProxy` instances.

## Important Notes

- Proxies are collected from public third-party sources.
- Each candidate is checked through the proxy using `url` before it is returned. The default endpoint is `https://api.ipify.org?format=json`; unresponsive proxies and unsuccessful responses are skipped. The check uses `source_timeout` and may add time to `fetch`.
- Proxy availability and response times can change at any moment.
- Not every source provides complete proxy metadata.
- A requested number of proxies is a target, not a guarantee. Results may contain fewer proxies than requested; a `count=1` request returns an empty list if none are found.
- Public proxies are unreliable and should not be used for sensitive information or credentials.

## Requirements

- Python 3.10 or higher

## License

This project is licensed under the MIT License.

## Links

- [GitHub Repository](https://github.com/pranavagrawal321/inproxy)
- [Report an Issue](https://github.com/pranavagrawal321/inproxy/issues)