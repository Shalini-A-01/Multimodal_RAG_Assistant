
from backend.vision.image_analyzer import analyze_image

def process_visuals(extracted):
    for page in extracted.get("pages", []):
        image_paths = []

        if page.get("image_path"):
            image_paths.append(page["image_path"])

        image_paths.extend(page.get("image_paths", []))

        descriptions = []

        for image_path in image_paths:
            try:
                description = analyze_image(image_path)
                descriptions.append(description)
            except Exception as error:
                descriptions.append(
                    f"Visual analysis unavailable: {error}"
                )

        page["visual_description"] = "\n\n".join(descriptions)

    return extracted