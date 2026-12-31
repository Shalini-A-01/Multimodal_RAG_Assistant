def create_chunks(documents):
    chunks = []

    for document in documents:
        document_id = document.get("document_id", "")
        filename = document.get("filename", "Unknown")

        for page in document.get("extracted", {}).get("pages", []):
            text = (
                page.get("text", "") + "\n\n"
                + page.get("visual_description", "")
            ).strip()
            if not text:
                continue

            start = 0
            chunk_size = 1000
            overlap = 150

            while start < len(text):
                content = text[start:start + chunk_size].strip()

                if content:
                    chunks.append({
                        "document_id": document_id,
                        "filename": filename,
                        "page": page.get("page", "Unknown"),
                        "text": content
                    })

                start += chunk_size - overlap

    return chunks