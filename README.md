<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:020617,45:45000f,100:ff1744&height=230&section=header&text=TubePlease%20Agent&fontSize=52&fontColor=ffffff&animation=twinkling&fontAlignY=38&desc=AI-Powered%20YouTube%20and%20Gmail%20Assistant&descAlignY=62&descSize=18" width="100%"/>

<br>

# 🎬 TubePlease Agent

### Your command. Your content. Your assistant.

A Flask-based assistant that turns natural-language commands into **YouTube playback** and **AI-generated Gmail drafts**.

<br>

[![Live Demo](https://img.shields.io/badge/▶%20Try%20the%20Live%20Demo-00C853?style=for-the-badge&logo=render&logoColor=white)](https://agent-ws2.onrender.com/)
[![GitHub](https://img.shields.io/badge/View%20Repository-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Azam-star/TubePlease-Agent)

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1.1-000000?style=for-the-badge&logo=flask&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-AI-4285F4?style=for-the-badge&logo=google&logoColor=white)
![YouTube](https://img.shields.io/badge/YouTube-Integration-FF0000?style=for-the-badge&logo=youtube&logoColor=white)
![Gmail](https://img.shields.io/badge/Gmail-Integration-EA4335?style=for-the-badge&logo=gmail&logoColor=white)
![Gunicorn](https://img.shields.io/badge/Gunicorn-WSGI-499848?style=for-the-badge&logo=gunicorn&logoColor=white)

</div>

<!--
  Add a screenshot or GIF of the app here, for example:
  <p align="center"><img src="docs/demo.gif" width="80%"/></p>
-->

---

## 📌 Contents

[What it does](#-what-is-tubeplease-agent) ·
[Features](#-features) ·
[Architecture](#-architecture) ·
[Project structure](#-project-structure) ·
[API](#-api-reference) ·
[Getting started](#-getting-started) ·
[Configuration](#-configuration) ·
[Errors](#-error-handling) ·
[Limitations](#-known-limitations) ·
[Security](#-security-notes) ·
[Roadmap](#-roadmap)

---

## 🧠 What is TubePlease Agent?

**TubePlease Agent** is a lightweight AI assistant that understands everyday commands and turns them into actions. Instead of switching between services, you give one command:

```text
Play Believer by Imagine Dragons
```

or:

```text
Write an email to professor@example.com asking for tomorrow's meeting.
```

The agent works out what you asked for and routes it to the right service:

- **Play commands** search YouTube and return an autoplay embed URL.
- **Email commands** go to Google Gemini, which writes the subject and body, and the agent returns a pre-filled Gmail compose link.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🎬 **YouTube Agent** | Searches YouTube and returns an embeddable autoplay URL for the first match |
| 📧 **Gmail Agent** | Converts a natural-language request into a professional email draft |
| 🤖 **Gemini AI** | Generates a concise subject and body, with a greeting and closing, without inventing facts |
| 🔗 **Gmail Compose Link** | Opens Gmail with recipient, subject and body already filled in |
| 🔁 **Retry Handling** | Failed Gemini calls are retried, with specific handling for rate limits |
| 🎙️ **Voice Assistant UI** | A dark, futuristic assistant interface at `/app`, with a separate landing page at `/` |
| 🌐 **REST API** | Clean JSON endpoints for external clients |
| ❤️ **Health Check** | `/health` endpoint for uptime monitoring |
| ⚡ **WSGI Ready** | `wsgi.py` entry point and Gunicorn support |

---

## 🏗️ Architecture

```text
                         ┌─────────────────────┐
                         │        USER         │
                         │  Natural Language   │
                         │       Command       │
                         └──────────┬──────────┘
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │    Flask Server     │
                         │      API Layer      │
                         └──────────┬──────────┘
                                    │
                       ┌────────────┴────────────┐
                       │                         │
                       ▼                         ▼
              ┌─────────────────┐      ┌─────────────────┐
              │  YouTube Agent  │      │   Gmail Agent   │
              │                 │      │                 │
              │ Command Parser  │      │ Email Detector  │
              │       ↓         │      │       ↓         │
              │ YouTube Search  │      │ Email Extractor │
              │       ↓         │      │       ↓         │
              │    Video ID     │      │   Gemini AI     │
              └────────┬────────┘      │       ↓         │
                       │               │  Email Draft    │
                       ▼               └────────┬────────┘
              ┌─────────────────┐               │
              │  YouTube Embed  │               ▼
              │       URL       │      ┌─────────────────┐
              └─────────────────┘      │  Gmail Compose  │
                                       │       URL       │
                                       └─────────────────┘
```

### 🎬 YouTube flow

```text
POST /youtube/play → read command → extract search query → search YouTube
                   → extract videoId → build embed URL → return JSON
```

### 📧 Gmail flow

```text
POST /agent → read command → detect email intent → extract recipient
            → Gemini generates SUBJECT + BODY → build Gmail compose URL → return JSON
```

---

## ⚙️ Technology Stack

| Technology | Purpose |
|---|---|
| 🐍 **Python** | Core language |
| 🌐 **Flask** | Backend web framework (app factory + blueprints) |
| 🤖 **Google Gemini** | AI email generation |
| ▶️ **YouTube** | Video search and playback |
| 📧 **Gmail** | Email composition via compose URL |
| 🔗 **Flask-CORS** | Cross-origin API access |
| 🦄 **Gunicorn** | Production WSGI server |

---

## 📁 Project Structure

```text
TubePlease-Agent/
├── app/
│   ├── __init__.py          App factory: registers blueprints, routes, /health
│   ├── gmail/
│   │   ├── __init__.py
│   │   ├── gmail_gen.py     Gemini request, retries, SUBJECT / BODY parsing
│   │   └── gmail_write.py   Recipient extraction, Gmail compose URL
│   ├── youtube/
│   │   ├── __init__.py
│   │   └── player.py        YouTube search and embed URL (blueprint)
│   └── templates/
│       ├── landing.html     Launch page          (GET /)
│       └── index.html       Assistant interface  (GET /app, /html)
├── requirements.txt
├── wsgi.py                  Entry point: app = create_app()
└── README.md
```

The design is modular: each service (Gmail, YouTube) lives in its own package, and the app factory in `app/__init__.py` wires them together. Adding a new service, such as Spotify, means adding a new package and registering it.

---

## 🔌 API Reference

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Landing page |
| `GET` | `/app` | Assistant interface |
| `GET` | `/html` | Assistant interface (alias) |
| `GET` | `/health` | Health check |
| `POST` | `/agent` | Gmail: command → AI-written email draft |
| `POST` | `/youtube/play` | YouTube: command → embed URL |

### `GET /health`

```json
{
  "status": "ok",
  "service": "Miuh AI Agent"
}
```

### `POST /agent`

Request:

```json
{
  "command": "Write an email to professor@example.com asking for a meeting tomorrow"
}
```

Response:

```json
{
  "success": true,
  "type": "email",
  "email_generated": true,
  "recipient": "professor@example.com",
  "subject": "Request for a Meeting",
  "body": "Dear Professor, ...",
  "gmail_url": "https://mail.google.com/..."
}
```

### `POST /youtube/play`

Request:

```json
{
  "command": "play Believer"
}
```

Response:

```json
{
  "success": true,
  "type": "youtube",
  "query": "play Believer",
  "url": "https://www.youtube.com/embed/..."
}
```

### Try it with curl

```bash
curl -X POST http://127.0.0.1:5000/youtube/play \
  -H "Content-Type: application/json" \
  -d '{"command": "play Believer"}'
```

```bash
curl -X POST http://127.0.0.1:5000/agent \
  -H "Content-Type: application/json" \
  -d '{"command": "Write an email to teacher@example.com asking for leave tomorrow"}'
```

---

## 🚀 Getting Started

### 🌐 Try it live

No setup needed: **👉 [https://agent-ws2.onrender.com/](https://agent-ws2.onrender.com/)**

> ⚠️ Hosted on Render's free tier. After a period of inactivity, the first request can take up to a minute while the server wakes up.

### 1️⃣ Clone

```bash
git clone https://github.com/Azam-star/TubePlease-Agent.git
cd TubePlease-Agent
```

### 2️⃣ Create a virtual environment

**Windows**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Set your Gemini key

See [Configuration](#-configuration) below.

### 5️⃣ Run

**Development (all platforms)**

```bash
flask --app wsgi run --debug
```

Open `http://127.0.0.1:5000`.

**Production-style (macOS / Linux)**

```bash
gunicorn wsgi:app
```

> Gunicorn does not run on Windows. Use the Flask command above, or WSL.

---

## 🔐 Configuration

| Variable | Required | Purpose |
|---|---|---|
| `Gemini_API_Key` | ✅ for email | Your Google Gemini API key |
| `GEMINI_MODEL` | Optional | Gemini model name to use |

**Windows PowerShell**

```powershell
$env:Gemini_API_Key="YOUR_API_KEY"
$env:GEMINI_MODEL="YOUR_MODEL_NAME"
```

**macOS / Linux**

```bash
export Gemini_API_Key="YOUR_API_KEY"
export GEMINI_MODEL="YOUR_MODEL_NAME"
```

Pick a model from [Google's current model list](https://ai.google.dev/gemini-api/docs/models), since older model names are retired over time. YouTube playback needs no API key.

> 🔒 Never commit API keys or `.env` files, and keep them out of screenshots and frontend code.

---

## 🧪 Example Commands

**🎬 YouTube**

```text
play Believer
play music Perfect
play youtube Shape of You
play Blinding Lights
```

**📧 Gmail**

```text
Write an email to teacher@example.com asking for leave tomorrow.
Draft an email to manager@example.com about the project update.
Compose mail to friend@example.com wishing them happy birthday.
```

---

## 🛡️ Error Handling

| Situation | Response |
|---|---|
| Missing command | `{"success": false, "message": "Command is required"}` |
| Not an email command | `{"success": false, "message": "Please give a Gmail command."}` |
| Song not found | `{"success": false, "message": "Could not find the song on YouTube"}` |
| Gemini failure or rate limit | The request is retried, then an error is returned |

---

## ⚠️ Known Limitations

- Commands are matched by simple patterns (`play ...`, `write an email to ...`), so unusual phrasing may not be recognised.
- The agent creates a Gmail **compose link**. It does not send email.
- One recipient is extracted per command.
- The first YouTube search result is used, with no ranking or confirmation.
- There is no authentication, rate limiting or automated test suite yet.
- Branding is mixed: the health endpoint reports "Miuh AI Agent" and the interface uses "MIUH AI".

---

## 🔐 Security Notes

Before exposing this widely:

- Keep API keys in environment variables only.
- Restrict CORS to your own frontend origin instead of allowing every origin.
- Add authentication, because `/agent` spends your Gemini quota.
- Add per-IP rate limiting.
- Validate and sanitise user input.
- Do not return raw exception messages in production.

---

## 🗺️ Roadmap

- [x] Deployed on Render
- [x] Landing page and assistant interface
- [ ] Rate limiting and restricted CORS
- [ ] API authentication
- [ ] Automated tests and CI/CD
- [ ] Docker support
- [ ] LLM-based intent detection and multi-command requests
- [ ] Direct sending through the Gmail API
- [ ] Spotify integration
- [ ] Text-to-speech replies
- [ ] Conversation history and memory

---

## 💡 What This Project Demonstrates

- Routing natural-language commands to the right service (intent routing)
- Flask app-factory and blueprint architecture
- Integrating an LLM (Gemini) with retries and structured output parsing
- REST API design with consistent JSON responses and errors
- Cloud deployment with Gunicorn on Render

---

## 👨‍💻 Author

<div align="center">

### Shaik Abdullah Azam

**B.Tech Artificial Intelligence & Data Science Student**

Building intelligent systems, AI applications and practical software projects.

<br>

<a href="https://github.com/Azam-star">
<img src="https://img.shields.io/badge/GitHub-Azam--star-181717?style=for-the-badge&logo=github&logoColor=white"/>
</a>

</div>

---

## ⭐ Support

If you find this project interesting:

- ⭐ Star the repository
- 🍴 Fork the project
- 🐛 Open an issue
- 💡 Suggest an improvement
- 🤝 Contribute

---

<div align="center">

### Built with 🧠 AI + 🐍 Python + ⚡ Flask

**From a simple command to a real-world action.**

<br>

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:ff1744,50:45000f,100:020617&height=120&section=footer" width="100%"/>

</div>
