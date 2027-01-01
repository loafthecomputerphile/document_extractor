from __future__ import annotations
import io, builtins, math, tempfile, shutil, os
from typing import (
    BinaryIO,
    IO,
    Any,
    TYPE_CHECKING,
    Callable
)

from pypdf import PdfWriter
import filetype
from PIL import Image

from dtypes import DocType
from tools import pipe

if TYPE_CHECKING:
    from data_model import CropBox




def binaryio_to_temp(stream: BinaryIO, suffix: str = "") -> str:
    stream.seek(0)

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
        shutil.copyfileobj(stream, temp_file)
        return temp_file.name


def delete_file(path: str) -> None:
    if os.path.exists(path):
        os.remove(path)


BLOCLKED_BUILTINS: set[str] = {
    "open",
    "eval",
    "exec",
    "compile",
    "__import__",
    "input",
    "breakpoint",
    "getattr",
    "setattr",
    "delattr",
    "globals",
    "locals",
    "vars",
}

restricted_globals: dict[str, Any] = {
    "__builtins__": {
        name: obj
        for name, obj in builtins.__dict__.items()
        if name not in BLOCLKED_BUILTINS
    },
    "math": math
}

restricted_globals.update({
    name: getattr(pipe, name)
    for name in pipe.__all__
})


def get_str_func(func_str: str, name: str = "func") -> Callable:
    exec(func_str, restricted_globals, restricted_globals)
    return restricted_globals[name]


def crop(image: Image.Image, crop_boxes: list[CropBox]) -> list[BinaryIO]:
    box: CropBox
    cropped_img: Image.Image
    img_stream: BinaryIO

    cropped_webp_streams: list[BinaryIO] = []

    for box in crop_boxes:
        # Crop returns a new PIL.Image object without modifying the original
        cropped_img = image.crop(box.to_tuple())

        img_stream = io.BytesIO()
        cropped_img.save(img_stream, format="WEBP", lossless=True, method=2)
        img_stream.seek(0)

        cropped_webp_streams.append(img_stream)

    return cropped_webp_streams


def binaryio_to_pil(stream: BinaryIO) -> Image.Image:
    stream.seek(0)  # Rewind cursor to the start of the stream
    img: Image.Image = Image.open(stream)
    # Force Pillow to read the image data into memory immediately
    img.load()
    return img


def check_file_type(stream: BinaryIO) -> DocType:
    # Save current position and read the header bytes
    pos: int = stream.tell()
    header: bytes = stream.read(261)
    stream.seek(pos)  # Reset stream position so it can be read again later

    kind = filetype.guess(header)
    if kind is None:
        return DocType.UNKNOWN

    if kind.mime == "application/pdf":
        return DocType.PDF
    elif kind.mime.startswith("image/"):
        return DocType.IMAGE

    return DocType.UNKNOWN


def pdf_to_binary_io(pdf: IO[Any]) -> BinaryIO:
    writer: PdfWriter = PdfWriter()
    writer.append(pdf)

    output: BinaryIO = io.BytesIO()
    writer.write(output)

    output.seek(0)
    return output
