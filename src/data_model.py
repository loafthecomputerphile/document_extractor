from __future__ import annotations
from typing import Callable, Any, TYPE_CHECKING, BinaryIO
from dataclasses import dataclass, field
from io import BytesIO

from util import binaryio_to_pil, crop, get_str_func
from ocr import OCR

if TYPE_CHECKING:
    from PIL.Image import Image


@dataclass(frozen=True)
class CropBox:
    name: str
    x: int
    y: int
    height: int
    width: int

    def to_tuple(self) -> tuple[int, int, int, int]:
        return (self.x, self.y, self.x+self.height, self.y+self.width)


@dataclass(frozen=True)
class CropResult:
    page_num: int
    data: BinaryIO
    crop_box: CropBox


@dataclass(frozen=True)
class ExtractedText:
    page_num: int
    text: str
    box: CropBox

    def name(self) -> str:
        return self.box.name


@dataclass()
class ExtractRule:
    name: str
    func_text: str

    def parse(self, extracted_text: ExtractedText) -> dict[str, str]:
        return get_str_func(self.func_text, "extract")(extracted_text)


@dataclass()
class DocumentPage:
    page_num: int
    crops: list[CropBox] = field(default_factory=list)


@dataclass()
class Document:
    doc_id: str
    extractor: Callable[[BinaryIO, list[CropBox]], ExtractedText]
    page_data: list[BinaryIO] = field(default_factory=list)
    page_crops: list[DocumentPage] = field(default_factory=list)

    def load(self, path: str) -> None:
        self.page_data = []
        import pypdfium2 as pdfium
        pdf: pdfium.PdfDocument = pdfium.PdfDocument(path)

        for page in pdf:
            bitmap: pdfium.PdfBitmap = page.render(scale=200 / 72)
            pil_image: Image = bitmap.to_pil()

            # Save as WebP into a BinaryIO stream
            img_stream = BytesIO()
            pil_image.save(
                img_stream,
                format="WEBP",
                lossless=True,
                method=4,     # Compression speed/quality trade-off (0=fast, 6=smallest size)
            )
            img_stream.seek(0)  # Rewind cursor to the start
            self.page_data.append(img_stream)

    def add_crops(self, page_num: int, crops: list[CropBox]) -> None:
        self.page_crops.append(
            DocumentPage(
                page_num=page_num,
                crops=crops
            )
        )

    def apply_crops(self) -> list[CropResult]:
        page: BinaryIO
        page_num: int
        result: list[CropResult] = []

        for page_crop in self.page_crops:
            page_num = page_crop.page_num
            page = self.page_data[page_crop.page_num]
            for i, crop_res in enumerate(crop(binaryio_to_pil(page), page_crop.crops)):
                result.append(
                    CropResult(
                        page_num=page_num,
                        data=crop_res,
                        crop_box=page_crop.crops[i]
                    )
                )

        return result

    def extract_crops(self, ocr_model: OCR, crop_results: list[CropResult]) -> list[ExtractedText]:
        crop_images: list[BinaryIO] = list(map(lambda x: x.data, crop_results))
        extracted_data: list[ExtractedText] = []

        for i, res in enumerate(ocr_model.extract(crop_images)):
            extracted_data.append(
                ExtractedText(
                    crop_results[i].page_num,
                    res, crop_results[i].crop_box
                )
            )

        return extracted_data

    def extract(self, document_rule: DocumentRule, extracted_text: list[ExtractedText]) -> dict[str, Any]:
        rule_names: list[str] = list(map(lambda x: x.name, document_rule.rules))
        results: dict[str, Any] = {}
        
        for extract in extracted_text:
            i: int = rule_names.index(extract.name())
            rule = document_rule.get_rule(i)
            results[extract.name()] = rule.parse(extract)

        return results


@dataclass()
class DocumentRule:
    doc_id: str
    verson: str
    rules: list[ExtractRule] = field(default_factory=list)

    def get_rule(self, index: int) -> ExtractRule:
        return self.rules[index]
