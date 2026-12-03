"""clusterdiff: image comparison that tolerates scattered noise but catches solid changes."""

from importlib.metadata import version

__version__: str = version("clusterdiff")

__all__ = ["__version__"]
