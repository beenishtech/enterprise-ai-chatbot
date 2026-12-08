# 🤖 Enterprise AI Customer Support Chatbot

An AI-powered customer support assistant built with **Flask** and the **Groq LLM API**. It understands user queries, generates intelligent responses, remembers the conversation, and presents everything in a clean, professional chat UI.

> Built as an Industry AI Project: *Enterprise AI Automation / Customer Support AI Assistant*.

## 🎯 Business Problem

Companies receive thousands of customer queries every day. Answering them manually is slow and expensive. This chatbot automatically answers common questions, so human agents can focus on complex cases, improving support efficiency and customer experience.

## ✨ Features

- **AI Chat System** – user sends a message, the LLM (Groq) generates a helpful reply
- **Conversation Memory** – remembers previous messages within a conversation
- **Professional AI Persona** – enterprise support system prompt
- **Error Handling** – empty messages, API errors, missing API keys
- **Secure API Management** – keys stored in `.env`, never committed to GitHub
- **Modern UI** – responsive chat interface, typing indicator, quick-reply chips, "New chat" button

## 🛠 Tech Stack

| Layer    | Technology                       |
|----------|----------------------------------|
| Backend  | Python, Flask, python-dotenv     |
| LLM      | Groq API (`llama-3.3-70b-versatile`) |
| Frontend | HTML, CSS, JavaScript            |
| Hosting  | Vercel                           |

## 📁 Project Structure

```
enterprise-ai-chatbot/
├── app.py
├── requirements.txt
├── .env.example
├── vercel.json
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

## 🚀 Installation & Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/enterprise-ai-chatbot.git
   cd enterprise-ai-chatbot
   ```
2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   ```
3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
4. **Add your API key** – get a free key from [console.groq.com](https://console.groq.com)
   ```bash
   cp .env.example .env          # Windows: copy .env.example .env
   ```
   Then edit `.env`:
   ```
   GROQ_API_KEY=your_real_key_here
   ```
5. **Run the app**
   ```bash
   python app.py
   ```
   Open http://127.0.0.1:5000

## ☁️ Deploy on Vercel

1. Push the project to GitHub (make sure `.env` is **not** included – it is in `.gitignore`).
2. Go to [vercel.com](https://vercel.com) → **Add New Project** → import your repo.
3. Under **Environment Variables**, add `GROQ_API_KEY`.
4. Click **Deploy**. Vercel uses `vercel.json` to run the Flask app.

> Note: On serverless platforms, server memory can reset between requests. The frontend therefore also sends recent history with each message, so conversation memory keeps working.

## 🧠 How It Works

1. The browser sends the user's message (plus session id and recent history) to `POST /chat`.
2. Flask validates input (empty message, missing key).
3. The system prompt + conversation history are sent to the Groq chat completions API.
4. The reply is stored in memory and returned to the UI.

## 🔐 Security

- API keys live only in `.env` / Vercel environment variables
- `.env` is git-ignored; `.env.example` shows required variables
- Messages are rendered with `textContent` to prevent XSS

## 📸 Screenshots

_Add your screenshots here after running the app:_

![Chat UI](screenshots/chat.png)

## 🔗 Links

- **GitHub Repo:** _add link_
- **Live Demo (Vercel):** _add link_

## 📄 License

MIT
