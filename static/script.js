
let currentMessages = [];
let chatHistory = JSON.parse(localStorage.getItem("ravi_chats") || "[]");

function saveHistory() {
    localStorage.setItem("ravi_chats", JSON.stringify(chatHistory));
}

function displayMessage(role, text) {
    const chatBox = document.getElementById("chat-box");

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
    content.textContent = text;

    message.appendChild(content);
    chatBox.appendChild(message);

    chatBox.scrollTop = chatBox.scrollHeight;
}

function renderHistory() {
    const list = document.getElementById("history-list");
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

    const title = currentMessages.find(m => m.role === "user")?.text
        || "New conversation";

    chatHistory.unshift({
        title: title.slice(0, 35),
        messages: [...currentMessages]
    });

    // Keep the latest 30 conversations
    chatHistory = chatHistory.slice(0, 30);

    saveHistory();
    renderHistory();
}

function loadChat(index) {
    const chat = chatHistory[index];

    currentMessages = [...chat.messages];

    const chatBox = document.getElementById("chat-box");
    chatBox.innerHTML = "";

    currentMessages.forEach(message => {
        displayMessage(message.role, message.text);
    });

    // Viewing a saved conversation does not restore its
    // conversation context to Gemini's backend.
    currentMessages = [...chat.messages];
}

async function clearChat() {
    if (currentMessages.length > 0) {
        saveCurrentChat();
    }

    try {
        const response = await fetch("/clear", {
            method: "POST"
        });

        if (!response.ok) {
            throw new Error("Could not reset the conversation.");
        }

        currentMessages = [];

        document.getElementById("chat-box").innerHTML = "";

        displayMessage(
            "bot",
            "Hello! I am Ravi AI. How can I help you today?"
        );

    } catch (error) {
        alert(error.message);
    }
}

function quickPrompt(prompt) {
    document.getElementById("user-input").value = prompt;
    sendMessage();
}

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

    loading.appendChild(avatar);
    loading.appendChild(loadingText);
    chatBox.appendChild(loading);

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ message })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.reply || "Server error");
        }

        loadingText.textContent = data.reply;

        currentMessages.push({
            role: "bot",
            text: data.reply
        });

        saveCurrentChat();

    } catch (error) {
        loadingText.textContent = "Error: " + error.message;

    } finally {
        sendButton.disabled = false;
        sendButton.textContent = "Send ➤";
        chatBox.scrollTop = chatBox.scrollHeight;
    }
}

document.getElementById("user-input").addEventListener(
    "keydown",
    function(event) {
        if (event.key === "Enter") {
            sendMessage();
        }
    }
);

renderHistory();
