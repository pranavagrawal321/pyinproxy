import unittest
from unittest.mock import patch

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

    def test_fetch_with_count_one_returns_empty_list_when_no_proxy_is_found(self):
        client = pyinproxy.InProxy()

        with patch.object(client, "_start_source_worker"):
            result = client.fetch(count=1, sites=[])

        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()
