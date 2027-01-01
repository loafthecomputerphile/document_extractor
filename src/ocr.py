from __future__ import annotations
import io
from typing import TYPE_CHECKING, BinaryIO, Any, Literal

from myna_ocr.pipeline import Converter

from util import binaryio_to_temp, delete_file

if TYPE_CHECKING:
    from myna_ocr.document import Page


class OCR:

    _converter: Converter | None = None

    def __init__(self, text_type: Literal["auto", "printed", "handwritten"] = "printed") -> None:
        self.text_type: str = text_type

    def setup_converter(self, threads: int = 2) -> None:
        if isinstance(self._converter, Converter):
            return

        self._converter = Converter("models/", threads=threads)

    def destroy(self) -> None:
        self._converter = None

    def _extractor(self, path: str) -> Page:
        if not isinstance(self._converter, Converter):
            raise TypeError()

        return next(self._converter.convert(path, text_type=self.text_type))[1]

    def extract(self, documents: list[BinaryIO]) -> list[str]:
        path: str
        document: BinaryIO
        page: Page

        if self._converter is None:
            raise ValueError("Engine not set up")

        results: list[str] = ["" for _ in documents]

        for i, document in enumerate(documents):
            path = binaryio_to_temp(document)
            page = self._extractor(path)
            delete_file(path)
            results[i] = page.markdown

        return results
