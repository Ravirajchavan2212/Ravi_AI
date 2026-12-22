# 🤖 Ravi AI — Personal AI Assistant

Ravi AI is an AI-powered personal assistant built with Python, Flask and Google Gemini. It combines conversational AI with memory, document retrieval, web search and AWS cloud storage integration.

**Live Demo:** https://ravi-ai-s9sg.onrender.com

## ✨ Features

- **AI Chatbot:** Conversational responses using Google Gemini.
- **AI Provider Configuration:** Supports configurable Gemini and NVIDIA API integrations.
- **Personal Memory:** Stores useful information for future interactions.
- **Conversation Interface:** Interactive web-based chat interface.
- **Web Search:** Retrieves information from online sources.
- **Document Processing:** Supports document upload and retrieval through the RAG pipeline.
- **Cloud Storage:** Integrates Amazon S3 for document storage.
- **Agent Modules:** Includes tools for planning and executing supported tasks.

## 🏗️ Architecture

```text
                User
                  |
                  v
          Flask Web Interface
                  |
                  v
             AI Engine
                  |
        +---------+---------+
        |         |         |
        v         v         v
      Gemini    Web       Memory
       API     Search
                  |
                  v
           RAG Pipeline
                  |
                  v
             Amazon S3
```

*Architecture is a simplified conceptual overview. Individual integrations depend on configuration and deployment environment.*

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application |
| Google Gemini API | AI responses |
| NVIDIA API | Alternative AI integration |
| HTML, CSS, JavaScript | Frontend |
| Amazon S3 | Cloud document storage |
| Boto3 | AWS SDK for Python |
| DDGS | Web search |
| JSON | Memory and data storage |
| Gunicorn | Production web server |

## 📁 Project Structure

```text
Ravi_AI/
├── agents/
├── core/
├── desktop/
├── rag/
├── static/
├── templates/
├── app.py
├── ai_engine.py
├── main.py
├── memory.py
├── nvidia_engine.py
├── question_understanding.py
├── s3_storage.py
├── tool_executor.py
├── tool_manager.py
├── web_tools.py
├── requirements.txt
├── .env.example
└── README.md
```

## 🚀 Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/Ravirajchavan2212/Ravi_AI.git
cd Ravi_AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create your local `.env` file using `.env.example` as a template.

Configure the required API keys:

```env
AI_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key
NVIDIA_API_KEY=your_nvidia_api_key
```

Never upload your real `.env` file or API keys to GitHub.

### 5. Configure AWS

For local development, configure AWS credentials using an appropriate secure AWS authentication method.

The application uses Amazon S3 for cloud document storage. Configure the required AWS region and bucket in the application.

### 6. Run the application

```bash
python app.py
```

Open the local address displayed by Flask in your browser.

## ☁️ AWS Integration

Ravi AI integrates Amazon S3 through the Boto3 SDK.

The S3 integration supports:

- Uploading documents.
- Listing stored files.
- Downloading documents.
- Deleting stored objects.

**Note:** Local AWS integration has been tested. Hosted deployment requires its own secure AWS authentication configuration.

## 🔐 Security

- API keys are stored in environment variables.
- `.env` is excluded from Git.
- Generated personal memory and local data are excluded from the repository.
- AWS credentials should never be hardcoded or committed.

## 🧪 Testing

The repository contains test modules covering areas such as:

- Agent planning and execution.
- Document loading and retrieval.
- Embedding and similarity.
- Memory management.
- AWS S3 operations.
- Tool management.

Run the tests using:

```bash
python -m pytest -v
```

## 🎯 Project Objective

The objective of Ravi AI is to build a practical personal AI assistant that combines conversational intelligence, memory, document understanding, web information retrieval and cloud integration.

The project is also an exploration of how AI applications can use cloud services to support useful real-world workflows.

## 👨‍💻 Developer

**Raviraj Chavan**

Project: Ravi AI

GitHub: https://github.com/Ravirajchavan2212

---

*Developed as an ongoing AI and cloud engineering project.*