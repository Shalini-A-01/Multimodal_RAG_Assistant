
import base64
import io
from pathlib import Path

from PIL import Image
from groq import Groq
from flask import current_app

def analyze_image(image_path):
    image_path = Path(image_path)

    with Image.open(image_path) as image:
        image = image.convert("RGB")
        image.thumbnail((1600, 1600))

        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=85)

    encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")
    image_url = f"data:image/jpeg;base64,{encoded}"

    client = Groq(api_key=current_app.config["GROQ_API_KEY"])

    response = client.chat.completions.create(
        model=current_app.config["GROQ_VISION_MODEL"],
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an expert visual document analyst. "
                    "Describe only information visible in the image. "
                    "Never invent values."
                )
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": """
Analyze this document image carefully.

If it contains a graph or chart, identify:
- Chart type
- Title
- X and Y axes and units
- Legend and series
- Visible values and labels
- Trends, comparisons and important observations

If it contains a diagram, explain its components,
connections, labels and flow.

If it contains a table, extract its headers and values.

For other images, describe the important visual content.
Mention uncertain or unreadable information explicitly.
Return a detailed, structured plain-text description.
"""
                    },
                    {
                        "type": "image_url",
                        "image_url": {"url": image_url}
                    }
                ]
            }
        ],
        temperature=0.2,
        max_completion_tokens=1200
    )

    return response.choices[0].message.content.strip()