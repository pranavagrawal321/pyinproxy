import unittest
from unittest.mock import Mock, patch

import pyinproxy
from pyinproxy import InvalidDataTypeException, NoProxyFoundException
from pyinproxy.models import Proxy


class ProxyTests(unittest.TestCase):
    def test_formats_proxy_url(self):
        proxy = Proxy(ip=" 192.0.2.1 ", port=8080, protocol="HTTP")

        self.assertEqual(proxy.proxy, "http://192.0.2.1:8080")
        self.assertEqual(str(proxy), proxy.proxy)
        self.assertEqual(repr(proxy), proxy.proxy)

    def test_formats_ipv6_proxy_url(self):
        proxy = Proxy(ip="2001:db8::1", port=1080, protocol="socks5")

        self.assertEqual(proxy.proxy, "socks5://[2001:db8::1]:1080")

    def test_formats_proxy_with_protocol_list_using_first_protocol(self):
        proxy = Proxy(ip="192.0.2.1", port=8080, protocol=["HTTP", "socks5"])

        self.assertEqual(proxy.proxy, "http://192.0.2.1:8080")
        self.assertEqual(proxy.protocol, ["HTTP", "socks5"])
        self.assertEqual(proxy.to_dict()["protocol"], ["HTTP", "socks5"])

    def test_extracts_all_valid_protocols_from_source_data(self):
        client = pyinproxy.InProxy()

        proxy = client._create_ip_object(
            {"ip": "192.0.2.1", "port": 8080, "protocol": ["HTTP", "socks5"]},
            {"FIELD_KEYS": {"ip": "ip", "port": "port", "protocol": "protocol"}},
        )

        self.assertEqual(proxy.protocol, ["http", "socks5"])

    def test_formats_proxy_without_port(self):
        proxy = Proxy(ip="192.0.2.1")

        self.assertEqual(proxy.proxy, "http://192.0.2.1")

    def test_to_dict_includes_formatted_url(self):
        proxy = Proxy(ip="192.0.2.1", port=8080, country="Example")

        self.assertEqual(
            proxy.to_dict(),
            {
                "ip": "192.0.2.1",
                "port": 8080,
                "protocol": "http",
                "country": "Example",
                "country_code": None,
                "state": None,
                "state_code": None,
                "city": None,
                "region": None,
                "continent": None,
                "timezone": None,
                "isp": None,
                "organization": None,
                "asn": None,
                "anonymity": None,
                "latency": None,
                "source": None,
                "continent_code": None,
                "pincode": None,
                "google": None,
                "proxy": "http://192.0.2.1:8080",
            },
        )

    def test_exceptions_are_public(self):
        self.assertTrue(issubclass(InvalidDataTypeException, Exception))
        self.assertTrue(issubclass(NoProxyFoundException, Exception))

    def test_proxy_model_is_not_public(self):
        self.assertFalse(hasattr(pyinproxy, "Proxy"))
        self.assertNotIn("Proxy", pyinproxy.__all__)

    def test_fetch_is_the_only_public_inproxy_method(self):
        public_methods = [
            name
            for name in dir(pyinproxy.InProxy)
            if not name.startswith("_") and callable(getattr(pyinproxy.InProxy, name))
        ]

        self.assertEqual(public_methods, ["fetch"])

    def test_fetch_with_count_one_returns_proxy_string(self):
        client = pyinproxy.InProxy()
        proxy = Proxy(ip="192.0.2.1", port=8080)

        with patch.object(
            client,
            "_start_source_worker",
            side_effect=lambda sites: client.output.update({proxy.proxy: proxy}),
        ):
            result = client.fetch(count=1, sites=[])

        self.assertEqual(result, "http://192.0.2.1:8080")

    def test_fetch_with_count_greater_than_one_returns_list(self):
        client = pyinproxy.InProxy()
        proxies = [
            Proxy(ip="192.0.2.1", port=8080),
            Proxy(ip="192.0.2.2", port=8080),
        ]

        with patch.object(
            client,
            "_start_source_worker",
            side_effect=lambda sites: client.output.update(
                {proxy.proxy: proxy for proxy in proxies}
            ),
        ):
            result = client.fetch(count=2, sites=[])

        self.assertEqual(result, proxies)

    def test_fetch_does_not_return_proxy_that_fails_connectivity_check(self):
        client = pyinproxy.InProxy()
        proxies = [
            Proxy(ip="192.0.2.1", port=8080),
            Proxy(ip="192.0.2.2", port=8080),
            Proxy(ip="192.0.2.3", port=8080),
        ]
        responses = [TimeoutError(), Mock(ok=False), Mock(ok=True)]

        with (
            patch(
                "pyinproxy.main.requests.get",
                side_effect=responses,
            ) as request,
            patch.object(
                client,
                "_start_source_worker",
                side_effect=lambda sites: [client._collect_proxy(proxy) for proxy in proxies],
            ),
        ):
            result = client.fetch(count=1, sites=[])

        self.assertEqual(result, proxies[2].proxy)
        self.assertEqual(request.call_count, 3)
        request.assert_called_with(
            "https://api.ipify.org?format=json",
            proxies={"http": proxies[2].proxy, "https": proxies[2].proxy},
            timeout=client.source_timeout,
        )

    def test_fetch_uses_custom_url(self):
        client = pyinproxy.InProxy()
        proxy = Proxy(ip="192.0.2.1", port=8080)
        check_url = "https://httpbin.org/ip"

        with (
            patch("pyinproxy.main.requests.get", return_value=Mock(ok=True)) as request,
            patch.object(
                client,
                "_start_source_worker",
                side_effect=lambda sites: client._collect_proxy(proxy),
            ),
        ):
            result = client.fetch(count=1, sites=[], url=check_url)

        self.assertEqual(result, proxy.proxy)
        request.assert_called_once_with(
            check_url,
            proxies={"http": proxy.proxy, "https": proxy.proxy},
            timeout=client.source_timeout,
        )

    def test_fetch_filters_by_single_protocol_string(self):
        client = pyinproxy.InProxy()
        proxies = [
            Proxy(ip="192.0.2.1", port=8080, protocol="http"),
            Proxy(ip="192.0.2.2", port=8080, protocol="https"),
        ]

        with (
            patch.object(client, "_is_proxy_working", return_value=True),
            patch.object(
                client,
                "_start_source_worker",
                side_effect=lambda sites: [client._collect_proxy(proxy) for proxy in proxies],
            ),
        ):
            result = client.fetch(count=10, sites=[], protocol=" HTTPS ")

        self.assertEqual(result, [proxies[1]])

    def test_fetch_filters_by_protocol_list_and_socks_family(self):
        client = pyinproxy.InProxy()
        proxies = [
            Proxy(ip="192.0.2.1", port=8080, protocol="http"),
            Proxy(ip="192.0.2.2", port=1080, protocol="socks4"),
            Proxy(ip="192.0.2.3", port=1080, protocol="socks5h"),
            Proxy(ip="192.0.2.4", port=8080, protocol="https"),
        ]

        with (
            patch.object(client, "_is_proxy_working", return_value=True),
            patch.object(
                client,
                "_start_source_worker",
                side_effect=lambda sites: [client._collect_proxy(proxy) for proxy in proxies],
            ),
        ):
            result = client.fetch(count=10, sites=[], protocol=["SOCKS", "http"])

        self.assertEqual(result, proxies[:3])

    def test_fetch_matches_any_protocol_from_proxy_protocol_list(self):
        client = pyinproxy.InProxy()
        proxy = Proxy(ip="192.0.2.1", port=8080, protocol=["http", "socks5"])

        with (
            patch.object(client, "_is_proxy_working", return_value=True),
            patch.object(
                client,
                "_start_source_worker",
                side_effect=lambda sites: client._collect_proxy(proxy),
            ),
        ):
            result = client.fetch(count=10, sites=[], protocol="socks")

        self.assertEqual(result, [proxy])

    def test_fetch_rejects_invalid_protocol_filter_types(self):
        client = pyinproxy.InProxy()

        with self.assertRaises(InvalidDataTypeException):
            client.fetch(protocol=123)

        with self.assertRaises(InvalidDataTypeException):
            client.fetch(protocol=["http", 5])

    def test_recent_proxy_is_skipped_until_cache_ttl_expires(self):
        client = pyinproxy.InProxy(proxy_cache_ttl=10)
        client.count = 2
        proxy = Proxy(ip="192.0.2.1", port=8080)

        with patch.object(client, "_is_proxy_working", return_value=True):
            with patch("pyinproxy.main.time.monotonic", return_value=100):
                self.assertTrue(client._collect_proxy(proxy))
                client.output.clear()
                client.output_count = 0
                self.assertFalse(client._collect_proxy(proxy))

            with patch("pyinproxy.main.time.monotonic", return_value=110):
                self.assertTrue(client._collect_proxy(proxy))

    def test_non_positive_proxy_cache_ttl_disables_recent_proxy_filter(self):
        client = pyinproxy.InProxy(proxy_cache_ttl=0)
        client.count = 2
        proxy = Proxy(ip="192.0.2.1", port=8080)

        with patch.object(client, "_is_proxy_working", return_value=True):
            self.assertTrue(client._collect_proxy(proxy))
            client.output.clear()
            client.output_count = 0

            self.assertTrue(client._collect_proxy(proxy))

    def test_fetch_with_count_one_returns_empty_list_when_no_proxy_is_found(self):
        client = pyinproxy.InProxy()

        with patch.object(client, "_start_source_worker"):
            result = client.fetch(count=1, sites=[])

        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()
