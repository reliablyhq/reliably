from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = "0.1.1"
except PackageNotFoundError:
    __version__ = "unknown"
