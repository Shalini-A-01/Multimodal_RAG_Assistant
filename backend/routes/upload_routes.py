
import os
import uuid
import json
from pathlib import Path

from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename

from backend.ingestion.document_loader import extract_document
from backend.vision.visual_processor import process_visuals

upload_bp = Blueprint("upload", __name__, url_prefix="/api")

@upload_bp.route("/upload", methods=["POST"])
def upload_files():

    files = request.files.getlist("files")

    if not files or all(not f.filename for f in files):
        return jsonify({
            "success": False,
            "error": "Select at least one file"
        }), 400

    results = []

    for file in files:

        if not file.filename:
            continue

        original_name = secure_filename(file.filename)
        extension = Path(original_name).suffix.lower().lstrip(".")

        if extension not in current_app.config["ALLOWED_EXTENSIONS"]:
            results.append({
                "filename": original_name,
                "success": False,
                "error": "Unsupported file type"
            })
            continue

        document_id = str(uuid.uuid4())
        stored_name = f"{document_id}_{original_name}"

        upload_path = (
            Path(current_app.config["UPLOAD_FOLDER"]) / stored_name
        )

        upload_path.parent.mkdir(parents=True, exist_ok=True)
        file.save(upload_path)

        try:
            extracted = extract_document(
                str(upload_path), extension
            )

            extracted = process_visuals(extracted)

            metadata = {
                "document_id": document_id,
                "filename": original_name,
                "stored_name": stored_name,
                "file_type": extension,
                "extracted": extracted
            }

            extracted_path = (
                Path(current_app.root_path)
                / "data"
                / "extracted"
                / f"{document_id}.json"
            )

            extracted_path.parent.mkdir(
                parents=True, exist_ok=True
            )

            extracted_path.write_text(
                json.dumps(metadata, ensure_ascii=False, indent=2),
                encoding="utf-8"
            )

            results.append({
                "success": True,
                "document_id": document_id,
                "filename": original_name,
                "pages": len(extracted.get("pages", [])),
                "characters": sum(
                    len(page.get("text", ""))
                    for page in extracted.get("pages", [])
                )
            })

        except Exception as error:
            print(f"Upload processing error: {error}")

            results.append({
                "success": False,
                "filename": original_name,
                "error": str(error)
            })

    if any(result.get("success") for result in results):
        try:
            from backend.rag.vector_store import rebuild_index

            count = rebuild_index()
            print(f"Indexed {count} chunks successfully")

        except Exception as error:
            print(f"Vector indexing failed: {error}")

    return jsonify({
        "success": any(r["success"] for r in results),
        "results": results
    }), 200