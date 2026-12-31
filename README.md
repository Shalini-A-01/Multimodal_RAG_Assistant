@'
# Multimodal RAG Assistant

An AI-powered document question-answering system built using Flask, Retrieval-Augmented Generation (RAG), FAISS, hybrid search, OCR, and Groq vision and language models.

## Features

- Upload PDF, PNG, JPG, DOCX, PPTX, XLSX, and TXT files.
- Extract text from supported document formats.
- OCR support for scanned PDFs and images.
- Analyze charts, diagrams, and visual content.
- Convert extracted content and visual descriptions into searchable chunks.
- Generate embeddings using Sentence Transformers.
- Store and search embeddings using FAISS.
- Combine semantic vector search and BM25 keyword search.
- Generate document-grounded answers using Groq LLM.
- Display source document and page references.
- Markdown-formatted answers with copy functionality.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript |
| LLM | Groq API |
| Text Model | openai/gpt-oss-20b |
| Vision Model | qwen/qwen3.8-27b |
| Embeddings | Sentence Transformers |
| Vector Database | FAISS |
| Keyword Search | BM25 |
| PDF Processing | PyMuPDF |
| OCR | Tesseract |
| Image Processing | Pillow |
| DOCX | python-docx |
| PPTX | python-pptx |
| XLSX | openpyxl |

## Architecture

1. **Document Upload:** Users upload supported documents through the web interface.
2. **Document Processing:** Text is extracted from documents. OCR is applied where required.
3. **Visual Analysis:** Extracted visual content is analyzed using a vision model and converted into textual descriptions.
4. **Chunking:** Extracted text and visual descriptions are divided into searchable chunks.
5. **Embedding Generation:** Sentence Transformers converts chunks into vector embeddings.
6. **Vector Storage:** FAISS stores embeddings for similarity-based retrieval.
7. **Hybrid Retrieval:** FAISS semantic search and BM25 keyword search identify relevant chunks.
8. **Answer Generation:** The Groq language model generates an answer using retrieved document context.
9. **Source References:** The application returns source document and page information with the answer.

## Project Structure

```text
Multimodal_RAG_Assistant/
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── backend/
│   ├── ingestion/
│   ├── vision/
│   ├── rag/
│   ├── routes/
│   ├── database/
│   └── utils/
├── frontend/
│   ├── templates/
│   └── static/
│       ├── css/
│       └── js/
├── data/
│   ├── uploads/
│   ├── extracted/
│   ├── image_cache/
│   ├── vector_store/
│   └── database/
└── tests/