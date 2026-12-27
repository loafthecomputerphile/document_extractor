from __future__ import annotations
import io
from typing import TYPE_CHECKING, BinaryIO

from pypdf import PdfReader, PdfWriter
from rapid_doc.main import RapidDoc
from rapid_doc.model.ocr.runtime import RapidOCR
from rapid_doc.utils.markdown_to_html import markdown_to_html

if TYPE_CHECKING:
    from rapid_doc import RapidDocOutput


class OCR:

    _engine: RapidDoc | None = None
    
    def __init__(self) -> None:
        ...

    def setup_engine(self) -> None:
        if isinstance(self._engine, RapidDoc):
            return

        self._engine = RapidDoc(parse_method="auto", lang="en")
        
    def destroy(self) -> None:
        self._engine = None

    def extract(self, documents: list[BinaryIO]) -> list[str]:
        if self._engine is None:
            raise ValueError("Engine not set up")
        
        results: list[RapidDocOutput] = self._engine(documents)

        return list(map(lambda x: markdown_to_html(x.markdown), results))

