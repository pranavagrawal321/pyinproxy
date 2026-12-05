__version__ = "0.1.1"

from .main import InProxy
from .exceptions import InvalidDataTypeException, NoProxyFoundException

__all__ = [
    "InProxy",
    "NoProxyFoundException",
]
