
from flask import Blueprint, request, jsonify, current_app
from groq import Groq

from backend.rag.hybrid_search import hybrid_search

chat_bp = Blueprint("chat", __name__, url_prefix="/api")

@chat_bp.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}

    question = data.get("question", "").strip()

    if not question:
        return jsonify({
            "success": False,
            "error": "Enter a question"
        }), 400

    api_key = current_app.config.get("GROQ_API_KEY")

    if not api_key:
        return jsonify({
            "success": False,
            "error": "Groq API key is missing"
        }), 500

    try:
        relevant_chunks = hybrid_search(question, top_k=10)

        if not relevant_chunks:
            return jsonify({
                "success": True,
                "answer": (
                    "I couldn't find relevant information "
                    "in your uploaded documents."
                ),
                "sources": []
            })

        context_parts = []

        for item in relevant_chunks:
            context_parts.append(
                f"""
Source: {item['filename']}
Page/Slide/Sheet: {item['page']}

Content:
{item['text']}
"""
            )

        context = "\n\n".join(context_parts)

        prompt = f"""
You are a precise multimodal document-grounded AI assistant.

RULES:
1. Answer using only the provided document context.
2. Never invent facts, figures, statistics or values.
3. If the context does not contain the answer, clearly say so.
4. Combine information from multiple relevant sources when necessary.
5. Explain technical concepts clearly.
6. Preserve numerical values exactly as provided.
7. Use headings and bullet points when useful.
8. Do not claim to have analyzed an image or graph unless its
   actual visual description or data is present in the context.
9. For questions about graphs and charts, inspect all retrieved
   chart descriptions and extracted text before answering.
10. If numerical values are present anywhere in the context,
    include every relevant value in the answer.
11. Never say values are missing if they are available in
    another retrieved chunk.
12. Explain overall trends, month-to-month changes, highest
    and lowest values whenever relevant.
    
DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
            model=current_app.config["GROQ_TEXT_MODEL"],
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a reliable RAG assistant. "
                        "Ground every answer in retrieved evidence."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2,
            max_tokens=1500
        )

        sources = []
        seen = set()

        for item in relevant_chunks:
            key = (
                item["document_id"],
                str(item["page"])
            )

            if key in seen:
                continue

            seen.add(key)

            sources.append({
                "document_id": item["document_id"],
                "filename": item["filename"],
                "page": item["page"]
            })

        return jsonify({
            "success": True,
            "answer": response.choices[0].message.content,
            "sources": sources
        })

    except Exception as error:
        current_app.logger.exception("Chat request failed")

        return jsonify({
            "success": False,
            "error": str(error)
        }), 500