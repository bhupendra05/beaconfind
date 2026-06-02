"""beaconfind — detect C2 beacons by timing periodicity."""
from __future__ import annotations

from .core import Beacon, detect, load_connections

__version__ = "0.1.0"
__all__ = ["detect", "load_connections", "Beacon"]
