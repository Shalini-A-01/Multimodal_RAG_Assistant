
from pathlib import Path
import fitz
from PIL import Image
import pytesseract
from docx import Document
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from openpyxl import load_workbook

BASE_DIR = Path(__file__).resolve().parents[2]
IMAGE_CACHE = BASE_DIR / "data" / "image_cache"

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

def extract_document(path, extension):
    path = Path(path)
    pages = []

    IMAGE_CACHE.mkdir(parents=True, exist_ok=True)

    if extension == "pdf":
        pdf = fitz.open(path)

        for number, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()
            visual_path = None

            # Detect embedded images and chart-like vector drawings.
            image_count = len(page.get_images(full=True))
            drawing_count = len(page.get_drawings())

            if image_count > 0 or drawing_count > 15:
                pix = page.get_pixmap(
                    matrix=fitz.Matrix(1.5, 1.5),
                    alpha=False
                )

                visual_path = IMAGE_CACHE / (
                    f"{path.stem}_page_{number}.jpg"
                )
                pix.save(str(visual_path))

            if len(text) < 30:
                pix = page.get_pixmap(
                    matrix=fitz.Matrix(2, 2),
                    alpha=False
                )
                image = Image.frombytes(
                    "RGB",
                    [pix.width, pix.height],
                    pix.samples
                )
                text = pytesseract.image_to_string(image)

            pages.append({
                "page": number,
                "text": text,
                "image_path": str(visual_path) if visual_path else None
            })

    elif extension in ("png", "jpg", "jpeg"):
        image = Image.open(path).convert("RGB")
        text = pytesseract.image_to_string(image)

        pages.append({
            "page": 1,
            "text": text,
            "image_path": str(path)
        })

    elif extension == "docx":
        doc = Document(path)
        text = "\n".join(p.text for p in doc.paragraphs)

        for table in doc.tables:
            for row in table.rows:
                text += "\n" + " | ".join(
                    cell.text for cell in row.cells
                )

        pages.append({"page": 1, "text": text})

    elif extension == "pptx":
        presentation = Presentation(path)

        for number, slide in enumerate(
            presentation.slides, start=1
        ):
            texts = []
            image_paths = []

            for shape_number, shape in enumerate(
                slide.shapes, start=1
            ):
                if shape.has_text_frame:
                    texts.append(shape.text)

                if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                    image_path = IMAGE_CACHE / (
                        f"{path.stem}_slide_{number}_"
                        f"image_{shape_number}.png"
                    )
                    image_path.write_bytes(shape.image.blob)
                    image_paths.append(str(image_path))

            pages.append({
                "page": number,
                "text": "\n".join(texts),
                "image_paths": image_paths
            })

    elif extension == "xlsx":
        workbook = load_workbook(path, data_only=True)

        for sheet in workbook.worksheets:
            rows = []

            for row in sheet.iter_rows(values_only=True):
                values = [
                    str(value)
                    for value in row
                    if value is not None
                ]
                if values:
                    rows.append(" | ".join(values))

            pages.append({
                "page": sheet.title,
                "text": "\n".join(rows)
            })

    elif extension == "txt":
        text = path.read_text(
            encoding="utf-8",
            errors="replace"
        )
        pages.append({"page": 1, "text": text})

    return {"pages": pages}