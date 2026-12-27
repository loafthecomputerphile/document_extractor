from copy import deepcopy
from pathlib import Path
from typing import BinaryIO
import io

from PIL import Image

from dtypes import DocumentData, DocType
from data_model import CropBox, ExtractedText
from util import check_file_type



def crop_pdf(document: BinaryIO, page_num: int = 0):
    import pypdfium2 as pdfium

    pdf = pdfium.PdfDocument(document)
    page = pdf[page_num]  # First page

    # Get page dimensions in PDF points (72 points = 1 inch)
    page_width, page_height = page.get_size()

    # Define crop boxes as (left, bottom, right, top) from bottom-left
    crop_boxes = [
        (50, 550, 300, 750),   # Region 1
        (50, 300, 500, 530),   # Region 2
    ]

    cropped_streams: list[BinaryIO] = []

    for left, bottom, right, top in crop_boxes:
        # Convert (left, bottom, right, top) into inset margins required by pypdfium2
        crop_margins = (
            left,
            bottom,
            page_width - right,
            page_height - top,
        )
        
        # Render only the cropped region at 300 DPI (scale = 300 / 72)
        bitmap = page.render(
            scale=300 / 72,
            crop=crop_margins,
        )
        pil_image = bitmap.to_pil()
        
        # Save directly into a BinaryIO stream
        img_stream = BytesIO()
        pil_image.save(img_stream, format="PNG")
        img_stream.seek(0)
        
        cropped_streams.append(img_stream)

    pdf.close()


def extract_text(data: DocumentData) -> str:
    raise NotImplementedError()
    return ""


def load_document_data(path: str | Path) -> BinaryIO:
    file_size = os.path.getsize(file_path)
    if file_size > 5:
        raise Error()

    buffer: BinaryIO 
    with open(path, "rb") as f:
        buffer = io.BytesIO(f.read())

    file_type: DocType = check_file_type(buffer)

    if file_type == DocType.UNKNOWN:
        raise TypeError("Invalid file type")

    return buffer

def crop_image(document: BinaryIO)


def extract_crop(document_data: BinaryIO, crop_box: CropBox) -> ExtractedText:
    if not isinstance(document_data, BinaryIO):
        raise TypeError("Invalid data. Not a document")

    document_segment: DocumentData = document_data.crop(
        crop_box.to_tuple()
    )

    extracted_text: ExtractedText = ExtractedText(
        text=extract_text(document_segment),
        location=deepcopy(crop_box)
    )

    return extracted_text
