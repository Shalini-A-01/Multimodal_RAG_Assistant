const fileInput = document.getElementById("fileInput");
const fileList = document.getElementById("fileList");
const dropzone = document.querySelector(".dropzone");

if (fileInput && fileList) {
    function showStatus(message) {
        fileList.replaceChildren();
        const status = document.createElement("p");
        status.className = "empty upload-status";
        status.textContent = message;
        fileList.appendChild(status);
    }

    function showFiles(results) {
        fileList.replaceChildren();

        results.forEach(result => {
            const item = document.createElement("div");
            item.className = "file-item";

            const name = document.createElement("strong");
            name.textContent = result.filename || "Uploaded file";

            const detail = document.createElement("span");
            detail.className = result.success ? "file-success" : "file-error";
            detail.textContent = result.success
                ? `✓ ${result.characters || 0} characters extracted`
                : `✕ ${result.error || "Upload failed"}`;

            item.append(name, detail);
            fileList.appendChild(item);
        });
    }

    async function uploadFiles(files) {
        if (!files.length) return;

        showStatus("Uploading and processing your documents...");

        const formData = new FormData();
        files.forEach(file => formData.append("files", file));

        try {
            const response = await fetch("/api/upload", {
                method: "POST",
                body: formData
            });

            const data = await response.json();

            if (!response.ok || !data.results) {
                showStatus(data.error || "Upload failed.");
                return;
            }

            showFiles(data.results);
        } catch (error) {
            showStatus("Upload failed: " + error.message);
        }
    }

    fileInput.addEventListener("change", () => {
        uploadFiles(Array.from(fileInput.files));
        fileInput.value = "";
    });

    if (dropzone) {
        ["dragenter", "dragover"].forEach(eventName => {
            dropzone.addEventListener(eventName, event => {
                event.preventDefault();
                dropzone.classList.add("drag-active");
            });
        });

        ["dragleave", "drop"].forEach(eventName => {
            dropzone.addEventListener(eventName, event => {
                event.preventDefault();
                dropzone.classList.remove("drag-active");
            });
        });

        dropzone.addEventListener("drop", event => {
            const files = Array.from(event.dataTransfer.files);
            uploadFiles(files);
        });
    }
}
