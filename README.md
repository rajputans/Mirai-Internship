# 🤖 AI Chat Bot with Chat History

A modern AI-powered chatbot built with **Streamlit** and **Groq API** that provides fast conversational responses while maintaining persistent chat history and implementing a simple rate-limiting system.

---

Live Demo URl:-https://mirai-internship-jyfp3ockmc4qwgcacj4js3.streamlit.app/

## ✨ Features

- 💬 AI-powered chatbot using Groq LLM
- 📝 Persistent chat history (saved locally)
- ⏳ Built-in rate limiting
- 📥 Download chat as a text file
- 🗑️ Clear chat history
- ⚡ Fast and responsive Streamlit interface
- 🔐 Environment variable support using `.env`

---

## 🛠️ Tech Stack

- Python
- Streamlit
- Groq API
- python-dotenv
- JSON
- Git & GitHub

---

## 📂 Project Structure

```
AI_chat_bot_with_history/
│── app.py
│── .env
│── chat_history.json
│── rate_limit.json
│── README.md
│── .gitignore
```

---

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/rajputans/Mirai-Internship.git
cd Mirai-Internship
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

**Windows**

```bash
venv\Scripts\activate
```

**Linux / macOS**

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install streamlit groq python-dotenv
```

---

## 🔑 Environment Variables

Create a `.env` file in the project root.

```env
GROQ_API_KEY=your_groq_api_key
```

---

## ▶️ Run the Application

```bash
streamlit run app.py
```

The application will open in your browser automatically.

---

## 📸 Features Overview

- AI Chat Interface
- Persistent Chat History
- Rate Limiting
- Download Chat Transcript
- Clear Chat Button

---

## 📌 Future Improvements

- User Authentication
- Multiple AI Models
- Dark/Light Theme Toggle
- Chat Search
- Database Storage
- Voice Input & Output

---

## 👨‍💻 Author

**Ansh Singh**

GitHub: https://github.com/rajputans

---

## ⭐ Support

If you like this project, consider giving it a ⭐ on GitHub.
