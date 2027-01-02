from __future__ import annotations
import json
from typing import Callable, Any, TYPE_CHECKING, BinaryIO
from dataclasses import dataclass, field, asdict
from io import BytesIO
from dacite import from_dict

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
    data: BinaryIO
    crop_box: CropBox


@dataclass(frozen=True)
class PageValidator:
    page_rule: str
    crops: list[CropBox] = field(default_factory=list)

    def is_valid(self, extracted_text: str) -> bool:
        return get_str_func(self.page_rule, "validate_page")(extracted_text)


@dataclass(frozen=True)
class Page:
    data: BinaryIO
    crops: list[CropBox] = field(default_factory=list)



@dataclass(frozen=True)
class ExtractedText:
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
    rule: DocumentRule
    page_crops: list[Page] = field(default_factory=list)

    def load(self, ocr_model: OCR, path: str) -> None:
        page_data: list[BinaryIO] = []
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
            page_data.append(img_stream)

        self.page_crops = self.rule.clean_pages(
            ocr_model, page_data
        )

    def _apply_crops(self) -> list[CropResult]:
        page: BinaryIO 
        result: list[CropResult] = []

        for page_crop in self.page_crops:
            page = page_crop.data
            crops = crop(binaryio_to_pil(page), page_crop.crops)
            for i, crop_res in enumerate(crops):
                result.append(
                    CropResult(
                        data=crop_res,
                        crop_box=page_crop.crops[i]
                    )
                )

        return result

    def extract_crops(self, ocr_model: OCR) -> list[ExtractedText]:
        crop_results: list[CropResult] = self._apply_crops()
        crop_images: list[BinaryIO] = list(map(lambda x: x.data, crop_results))
        extracted_data: list[ExtractedText] = []

        for i, res in enumerate(ocr_model.extract(crop_images)):
            extracted_data.append(
                ExtractedText(
                    res, crop_results[i].crop_box
                )
            )

        return extracted_data

    def extract(self, extracted_text: list[ExtractedText]) -> dict[str, Any]:
        rule_names: list[str] = list(map(lambda x: x.name, self.rule.rules))
        results: dict[str, Any] = {}
        
        for extract in extracted_text:
            i: int = rule_names.index(extract.name())
            rule = self.rule.get_rule(i)
            results[extract.name()] = rule.parse(extract)

        return results


@dataclass()
class DocumentRule:
    doc_id: str
    version: str
    page_validators: list[PageValidator] = field(default_factory=list)
    rules: list[ExtractRule] = field(default_factory=list)

    def get_rule(self, index: int) -> ExtractRule:
        return self.rules[index]

    def save(self, path: str) -> None:
        with open(path, "w") as file:
            json.dump(asdict(self), file)

    def clean_pages(self, ocr_model: OCR, page_data: list[BinaryIO]) -> list[Page]:
        results: list[Page] = []

        def is_valid(text_data: str) -> Callable[[PageValidator], bool]:
            return lambda val: val.is_valid(text_data)

        for data in page_data:
            text: str = ocr_model.extract([data])[0]
            for validator in filter(is_valid(text), self.page_validators):
                results.append(Page(data, validator.crops))   
                break
        return results

    @classmethod
    def load(cls, path: str) -> DocumentRule:
        with open(path, "r") as file:
            data: dict[str, Any] = json.load(file)

        return from_dict(data_class=DocumentRule, data=data) 

