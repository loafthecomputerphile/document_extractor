from __future__ import annotations
from typing import TypeAlias, BinaryIO
import enum

from PIL.Image import Image


class DocType(enum.Enum):
    PDF = "pdf"
    IMAGE = "image"
    UNKNOWN = "unknown"



DocumentData: TypeAlias = Image | BinaryIO
