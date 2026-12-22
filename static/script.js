function getCsrfHeaders(extraHeaders = {}) {
    const tokenElement = document.querySelector(
        'meta[name="csrf-token"]'
    );

    if (!tokenElement) {
        throw new Error("CSRF token not found.");
    }

    return {
        ...extraHeaders,
        "X-CSRFToken": tokenElement.content
    };
}
let currentMessages = [];
let chatHistory = JSON.parse(localStorage.getItem("ravi_chats") || "[]");

const markdownParser = window.markdownit
    ? window.markdownit({ breaks: true, linkify: true })
    : null;


// ==========================================
// CHAT FUNCTIONS
// ==========================================

function renderMessageContent(element, text, role) {
    if (role === "bot" && markdownParser && window.DOMPurify) {
        element.innerHTML = DOMPurify.sanitize(
            markdownParser.render(text)
        );
    } else {
        element.textContent = text;
    }
}


function displayMessage(role, text) {
    const chatBox = document.getElementById("chat-box");

    // Remove welcome screen when conversation starts.
    const welcome = chatBox.querySelector(".welcome-screen");
    if (welcome) welcome.remove();

    const message = document.createElement("div");
    message.className = "message " + role;

    if (role === "bot") {
        const avatar = document.createElement("div");
        avatar.className = "avatar";
        avatar.textContent = "R";
        message.appendChild(avatar);
    }

    const content = document.createElement("div");
    content.className = "message-content";

    renderMessageContent(content, text, role);

    message.appendChild(content);
    chatBox.appendChild(message);

    chatBox.scrollTop = chatBox.scrollHeight;
}


function saveHistory() {
    localStorage.setItem("ravi_chats", JSON.stringify(chatHistory));
}


function renderHistory() {
    const list = document.getElementById("history-list");
    if (!list) return;

    list.innerHTML = "";

    chatHistory.forEach((chat, index) => {
        const button = document.createElement("button");

        button.className = "history-item";
        button.textContent = chat.title;
        button.onclick = () => loadChat(index);

        list.appendChild(button);
    });
}


function saveCurrentChat() {
    if (currentMessages.length === 0) return;

    const title = currentMessages.find(
        message => message.role === "user"
    )?.text || "New conversation";

    chatHistory.unshift({
        title: title.slice(0, 35),
        messages: [...currentMessages]
    });

    chatHistory = chatHistory.slice(0, 30);

    saveHistory();
    renderHistory();
}


function loadChat(index) {
    const chat = chatHistory[index];
    if (!chat) return;

    currentMessages = [...chat.messages];

    const chatBox = document.getElementById("chat-box");
    chatBox.innerHTML = "";

    currentMessages.forEach(message => {
        displayMessage(message.role, message.text);
    });

    showSection("chat");
}


async function clearChat() {
    if (currentMessages.length > 0) {
        saveCurrentChat();
    }

    try {
        const response = await fetch("/clear", {
            method: "POST",
            headers: getCsrfHeaders()
        });

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        currentMessages = [];

        document.getElementById("chat-box").innerHTML = "";

        const welcome = document.createElement("div");
        welcome.className = "welcome-screen";

        welcome.innerHTML = `
            <div class="welcome-icon">✦</div>
            <p class="welcome-tag">YOUR PERSONAL AI WORKSPACE</p>
            <h2>Hello, Ravi! 👋</h2>
            <h3>What would you like to create today?</h3>
            <p class="welcome-description">
                Think, learn, build and explore.
                Your AI assistant is ready to help.
            </p>
            <div class="welcome-capabilities">
                <div class="capability-card"
                     onclick="quickPrompt('Explain a technical topic step by step.')">
                    <span>📚</span>
                    <strong>Learn</strong>
                    <small>Understand new concepts</small>
                </div>
                <div class="capability-card"
                     onclick="quickPrompt('Help me with Python programming.')">
                    <span>💻</span>
                    <strong>Code</strong>
                    <small>Build something useful</small>
                </div>
                <div class="capability-card"
                     onclick="quickPrompt('Suggest innovative AI and electronics projects.')">
                    <span>🚀</span>
                    <strong>Build</strong>
                    <small>Explore project ideas</small>
                </div>
                <div class="capability-card"
                     onclick="showSection('documents')">
                    <span>☁️</span>
                    <strong>Documents</strong>
                    <small>Manage cloud files</small>
                </div>
            </div>
        `;

        document.getElementById("chat-box").appendChild(welcome);

    } catch (error) {
        console.error("Clear Chat Error:", error);
        alert("Could not clear conversation: " + error.message);
    }
}


function quickPrompt(prompt) {
    document.getElementById("user-input").value = prompt;
    sendMessage();
}


// ==========================================
// APPROVAL SYSTEM
// ==========================================

function displayApprovalCard(container, approval) {
    const card = document.createElement("div");
    card.className = "approval-card";

    const heading = document.createElement("h3");
    heading.textContent = "File Creation Approval";

    const filename = document.createElement("p");
    filename.textContent = "File: " + approval.file_path;

    const operation = document.createElement("p");
    operation.textContent = "Operation: " + approval.operation;

    const description = document.createElement("p");
    description.textContent = "Do you want Ravi AI to create this file?";

    const approveButton = document.createElement("button");
    approveButton.textContent = "Approve";
    approveButton.className = "approve-button";

    const rejectButton = document.createElement("button");
    rejectButton.textContent = "Reject";
    rejectButton.className = "reject-button";

    const buttonArea = document.createElement("div");
    buttonArea.className = "approval-buttons";

    buttonArea.append(approveButton, rejectButton);

    card.append(
        heading,
        filename,
        operation,
        description,
        buttonArea
    );

    container.appendChild(card);

    approveButton.addEventListener("click", () => {
        handleApprovalDecision(
            approval.approval_id,
            "approve",
            card,
            approveButton,
            rejectButton
        );
    });

    rejectButton.addEventListener("click", () => {
        handleApprovalDecision(
            approval.approval_id,
            "reject",
            card,
            approveButton,
            rejectButton
        );
    });
}


async function handleApprovalDecision(
    approvalId,
    decision,
    card,
    approveButton,
    rejectButton
) {
    if (approveButton.disabled || rejectButton.disabled) return;

    approveButton.disabled = true;
    rejectButton.disabled = true;

    const endpoint = decision === "approve" ? "/approve" : "/reject";

    try {
        const response = await fetch(endpoint, {
            method: "POST",
            headers: getCsrfHeaders({
                "Content-Type": "application/json"
            }),
            body: JSON.stringify({ approval_id: approvalId })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Request failed.");
        }

        const result = document.createElement("p");
        result.className = "approval-result";
        result.textContent = data.message || "Operation completed.";

        card.appendChild(result);

        approveButton.remove();
        rejectButton.remove();

        currentMessages.push({
            role: "bot",
            text: result.textContent
        });

        saveCurrentChat();

    } catch (error) {
        console.error("Approval Error:", error);

        const errorMessage = document.createElement("p");
        errorMessage.className = "approval-error";
        errorMessage.textContent = "Error: " + error.message;

        card.appendChild(errorMessage);

        approveButton.disabled = false;
        rejectButton.disabled = false;
    }
}


// ==========================================
// SEND CHAT MESSAGE
// ==========================================

async function sendMessage() {
    const input = document.getElementById("user-input");
    const sendButton = document.getElementById("send-button");

    const message = input.value.trim();

    if (!message || sendButton.disabled) return;

    displayMessage("user", message);

    currentMessages.push({
        role: "user",
        text: message
    });

    input.value = "";

    sendButton.disabled = true;
    sendButton.textContent = "Thinking...";

    const chatBox = document.getElementById("chat-box");

    const loading = document.createElement("div");
    loading.className = "message bot";

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = "R";

    const loadingText = document.createElement("div");
    loadingText.className = "message-content";
    loadingText.textContent = "Ravi is thinking...";

    loading.append(avatar, loadingText);
    chatBox.appendChild(loading);

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: getCsrfHeaders({
                "Content-Type": "application/json"
            }),
            body: JSON.stringify({ message })
        });

        const responseText = await response.text();

        let data;

        try {
            data = JSON.parse(responseText);
        } catch {
            throw new Error(
                `Invalid JSON response. HTTP ${response.status}`
            );
        }

        if (!response.ok) {
            throw new Error(
                data.reply || data.error || `HTTP ${response.status}`
            );
        }

        const reply = data.reply || "Ravi did not return a response.";

        renderMessageContent(loadingText, reply, "bot");

        currentMessages.push({
            role: "bot",
            text: reply
        });

        if (
            data.type === "approval_required" &&
            data.approval?.approval_id
        ) {
            displayApprovalCard(loading, data.approval);
        }

        saveCurrentChat();

    } catch (error) {
        console.error("Ravi AI Error:", error);
        loadingText.textContent = "Error: " + error.message;

    } finally {
        sendButton.disabled = false;
        sendButton.textContent = "Send ➤";
        chatBox.scrollTop = chatBox.scrollHeight;
    }
}


// ==========================================
// SECTION NAVIGATION
// ==========================================

function showSection(section) {
    const chatSection = document.getElementById("chat-section");
    const documentsSection = document.getElementById("documents-section");

    const chatNav = document.getElementById("chat-nav");
    const documentsNav = document.getElementById("documents-nav");

    const pageTitle = document.getElementById("page-title");
    const pageDescription = document.getElementById("page-description");

    if (section === "documents") {
        chatSection.style.display = "none";
        documentsSection.style.display = "flex";

        chatNav.classList.remove("active");
        documentsNav.classList.add("active");

        pageTitle.textContent = "My Documents";
        pageDescription.textContent = "Manage your AWS cloud storage";

        loadDocuments();

    } else {
        documentsSection.style.display = "none";
        chatSection.style.display = "flex";

        documentsNav.classList.remove("active");
        chatNav.classList.add("active");

        pageTitle.textContent = "AI Assistant";
        pageDescription.textContent =
            "Your intelligent personal companion";
    }
}


// ==========================================
// AWS DOCUMENT MANAGEMENT
// ==========================================

function setUploadStatus(message, success = true) {
    const status = document.getElementById("upload-status");

    status.textContent = message;
    status.style.color = success ? "#34D399" : "#FB7185";
}


// Select a file
const documentInput = document.getElementById("document-input");
const chooseFileButton = document.getElementById("choose-file-button");

if (chooseFileButton && documentInput) {

    chooseFileButton.addEventListener("click", () => {
        documentInput.click();
    });

    documentInput.addEventListener("change", () => {
        const file = documentInput.files[0];

        document.getElementById("selected-file").textContent =
            file ? file.name : "No file selected";

        setUploadStatus("");
    });
}


// Upload file to AWS
async function uploadDocument() {
    const input = document.getElementById("document-input");
    const file = input.files[0];

    if (!file) {
        setUploadStatus("Please select a file first.", false);
        return;
    }

    const allowedExtensions = ["txt", "md"];
    const extension = file.name.split(".").pop().toLowerCase();

    if (!allowedExtensions.includes(extension)) {
        setUploadStatus("Only TXT and MD files are supported.", false);
        return;
    }

    if (file.size > 5 * 1024 * 1024) {
        setUploadStatus("Maximum file size is 5 MB.", false);
        return;
    }

    const button = document.getElementById("choose-file-button");

    button.disabled = true;
    button.textContent = "Uploading...";

    setUploadStatus("Uploading document to AWS S3...");

    try {
        const formData = new FormData();
        formData.append("file", file);

        const response = await fetch("/upload", {
            method: "POST",
            headers: getCsrfHeaders(),
            body: formData
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "Upload failed.");
        }

        setUploadStatus("✓ " + data.message);

        input.value = "";
        document.getElementById("selected-file").textContent =
            "No file selected";

        await loadDocuments();

    } catch (error) {
        console.error("Upload Error:", error);
        setUploadStatus(error.message, false);

    } finally {
        button.disabled = false;
        button.textContent = "Choose a file";
    }
}


// Display documents
function renderDocuments(documents) {
    const container = document.getElementById("document-list");
    container.innerHTML = "";

    if (!documents || documents.length === 0) {
        container.innerHTML = `
            <div class="empty-documents">
                <span>📂</span>
                <h3>No documents found</h3>
                <p>Upload your first document to AWS S3.</p>
            </div>
        `;
        return;
    }

    documents.forEach(file => {
        const item = document.createElement("div");
        item.className = "document-item";

        const icon = document.createElement("div");
        icon.className = "document-icon";
        icon.textContent = file.filename.toLowerCase().endsWith(".md")
            ? "📝" : "📄";

        const details = document.createElement("div");
        details.className = "document-details";

        const name = document.createElement("strong");
        name.textContent = file.filename.replace(
    /^[0-9a-f]{32}_/i,
    ""
);

        const location = document.createElement("small");
        location.textContent = "AWS S3 Cloud Storage";

        details.append(name, location);

        const actions = document.createElement("div");
        actions.className = "document-actions";

        const downloadButton = document.createElement("button");
        downloadButton.textContent = "↓ Download";
        downloadButton.addEventListener("click", () => {
            downloadDocument(file.key, file.filename);
        });

        const deleteButton = document.createElement("button");
        deleteButton.textContent = "Delete";
        deleteButton.className = "delete-document";
        deleteButton.addEventListener("click", () => {
            deleteDocument(file.key, file.filename);
        });

        actions.append(downloadButton, deleteButton);
        item.append(icon, details, actions);
        container.appendChild(item);
    });
}
// Retrieve documents from AWS
async function loadDocuments() {
    const container = document.getElementById("document-list");

    container.innerHTML = `
        <div class="empty-documents">
            <span>☁️</span>
            <h3>Loading documents...</h3>
        </div>
    `;

    try {
        const response = await fetch("/documents");
        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "Could not load documents.");
        }

        renderDocuments(data.documents);

    } catch (error) {
        console.error("Document Listing Error:", error);

        container.innerHTML = `
            <div class="empty-documents">
                <span>⚠️</span>
                <h3>Unable to load documents</h3>
                <p>${escapeHtml(error.message)}</p>
            </div>
        `;
    }
}


// Download document
async function downloadDocument(key, filename) {
    try {
        const response = await fetch("/download", {
            method: "POST",
            headers: getCsrfHeaders({
                "Content-Type": "application/json"
            }),
            body: JSON.stringify({ key })
        });

        if (!response.ok) {
            let message = "Download failed.";

            try {
                const data = await response.json();
                message = data.message || message;
            } catch {}

            throw new Error(message);
        }

        const blob = await response.blob();
        const url = URL.createObjectURL(blob);

        const link = document.createElement("a");
        link.href = url;
        link.download = filename;

        document.body.appendChild(link);
        link.click();
        link.remove();

        setTimeout(() => URL.revokeObjectURL(url), 1000);

    } catch (error) {
        console.error("Download Error:", error);
        alert(error.message);
    }
}


// Delete document
async function deleteDocument(key, filename) {
    const confirmed = confirm(
        `Are you sure you want to delete "${filename}" from AWS S3?`
    );

    if (!confirmed) return;

    try {
        const response = await fetch("/delete", {
            method: "DELETE",
            headers: getCsrfHeaders({
                "Content-Type": "application/json"
            }),
            body: JSON.stringify({ key })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "Delete failed.");
        }

        await loadDocuments();

    } catch (error) {
        console.error("Delete Error:", error);
        alert(error.message);
    }
}


// Escape text before placing it inside HTML.
function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[character]);
}


// Refresh documents button
const refreshButton = document.getElementById("refresh-documents");

if (refreshButton) {
    refreshButton.addEventListener("click", loadDocuments);
}


// Connect upload button
if (chooseFileButton) {
    chooseFileButton.addEventListener("dblclick", uploadDocument);
}


// Upload on selecting a file using a separate action.
// The existing button remains the file picker; create an upload action.
if (chooseFileButton) {
    const uploadButton = document.createElement("button");

    uploadButton.id = "upload-document-button";
    uploadButton.textContent = "Upload to AWS ☁️";
    uploadButton.type = "button";

    uploadButton.style.display = "none";

    chooseFileButton.parentNode.insertBefore(
        uploadButton,
        document.getElementById("selected-file")
    );

    documentInput.addEventListener("change", () => {
        uploadButton.style.display =
            documentInput.files.length ? "inline-block" : "none";
    });

    uploadButton.addEventListener("click", uploadDocument);
}


// ==========================================
// INITIALIZATION
// ==========================================

const userInput = document.getElementById("user-input");

if (userInput) {
    userInput.addEventListener("keydown", event => {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            sendMessage();
        }
    });
}

renderHistory();
