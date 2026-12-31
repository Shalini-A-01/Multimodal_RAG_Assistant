const chatForm = document.getElementById("chatForm");
const questionInput = document.getElementById("questionInput");
const chatMessages = document.getElementById("chatMessages");

if (chatForm && questionInput && chatMessages) {
    function addMessage(message, className) {
        const element = document.createElement("div");
        element.className = className;

        if (className === "assistant-message") {
            const content = document.createElement("div");
            content.className = "markdown-content";

            // Remove unnecessary escaping returned by some LLM responses.
            const cleaned = String(message)
                .replace(/\\([*_#`~])/g, "$1");

            const rawHTML = marked.parse(cleaned);
            content.innerHTML = DOMPurify.sanitize(rawHTML);

            element.appendChild(content);

            const copyButton = document.createElement("button");
            copyButton.className = "copy-answer";
            copyButton.type = "button";
            copyButton.textContent = "Copy answer";

            copyButton.addEventListener("click", async () => {
                try {
                    await navigator.clipboard.writeText(content.innerText);
                    copyButton.textContent = "Copied!";
                    setTimeout(() => {
                        copyButton.textContent = "Copy answer";
                    }, 1500);
                } catch {
                    copyButton.textContent = "Copy unavailable";
                }
            });

            element.appendChild(copyButton);
        } else {
            element.textContent = message;
        }

        chatMessages.appendChild(element);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        return element;
    }

    function addSources(sources) {
        if (!sources || !sources.length) return;

        const container = document.createElement("div");
        container.className = "source-container";

        const heading = document.createElement("div");
        heading.className = "source-heading";
        heading.textContent = "Sources";
        container.appendChild(heading);
const uniqueSources = [
    ...new Map(
        sources.map(source => [
            `${source.filename}|${String(source.page)}`,
            source
        ])
    ).values()
];

uniqueSources.forEach(source => {
            const item = document.createElement("div");
            item.className = "source-item";

            const icon = document.createElement("span");
            icon.className = "source-icon";
            icon.textContent = "PDF";

            const details = document.createElement("div");
            details.className = "source-details";

            const filename = document.createElement("strong");
            filename.textContent = source.filename || "Document";

            const page = document.createElement("span");
            page.textContent = `Page / Slide / Sheet: ${source.page}`;

            details.append(filename, page);
            item.append(icon, details);
            container.appendChild(item);
        });

        chatMessages.appendChild(container);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function hideWelcome() {
        const welcome = chatMessages.querySelector(".welcome-message");
        if (welcome) welcome.remove();
    }

    document.querySelectorAll(".suggestion-card").forEach(card => {
        card.addEventListener("click", () => {
            questionInput.value = card.dataset.question || "";
            questionInput.focus();
        });
    });

    chatForm.addEventListener("submit", async event => {
        event.preventDefault();

        const question = questionInput.value.trim();
        if (!question) return;

        hideWelcome();
        addMessage(question, "user-message");
        questionInput.value = "";

        const loading = document.createElement("div");
        loading.className = "assistant-message loading-message";
        loading.innerHTML = `
            <span class="typing-dots">
                <span></span><span></span><span></span>
            </span>
            <span>Searching your documents...</span>
        `;
        chatMessages.appendChild(loading);
        chatMessages.scrollTop = chatMessages.scrollHeight;

        const submitButton = chatForm.querySelector('button[type="submit"]');
        if (submitButton) submitButton.disabled = true;

        try {
            const response = await fetch("/api/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ question })
            });

            const data = await response.json();
            loading.remove();

            if (!response.ok || !data.success) {
                addMessage(data.error || "Something went wrong.", "assistant-message");
            } else {
                addMessage(data.answer || "No answer was returned.", "assistant-message");
                addSources(data.sources);
            }
        } catch (error) {
            loading.remove();
            addMessage("Unable to connect to the server: " + error.message, "assistant-message");
        } finally {
            if (submitButton) submitButton.disabled = false;
            questionInput.focus();
        }
    });
}
