# 🎙️ Jarvis Virtual Assistant

Jarvis is a voice-controlled virtual assistant written in Python. It features both a traditional CLI terminal interface and a modern, premium **web-based GUI dashboard**. 

Jarvis listens to your voice commands, performs system actions (like opening Google, YouTube, and social media), fetches the latest news headlines, plays tracks from a custom music library, and leverages OpenAI's GPT models to chat and answer queries.

## 🗺️ System Architecture

Below is the system workflow and architecture diagram representing how Jarvis processes inputs and handles services:

```mermaid
flowchart TD
    User([User])
    
    %% Inputs
    User -->|Voice Command| SR[Speech Recognition]
    User -->|Text Command / GUI| GUI[Web GUI Dashboard]
    
    %% Internal flow
    SR -->|Transcribed Text| Core[Jarvis Logic Core]
    GUI -->|REST API Request| Flask[Flask Backend Server]
    Flask --> Core
    
    %% Processing / APIs
    Core -->|Web Actions| Web[Web Browser Controller]
    Core -->|Fetch Headlines| NewsAPI[NewsAPI Service]
    Core -->|Query LLM| GPT[OpenAI GPT-4o-mini]
    
    %% Outputs
    Web -->|Open Web & Music Links| OutputWindow[Web Browser]
    NewsAPI -->|Top Headlines JSON| Core
    GPT -->|Response Message| Core
    
    Core -->|Generate Audio| TTS[Google Text-to-Speech]
    TTS -->|Play audio| Audio[Pygame Mixer Audio]
    Core -->|Render Message| GUI
    
    %% Styling
    style User fill:#c084fc,stroke:#a855f7,stroke-width:2px
    style Core fill:#60a5fa,stroke:#3b82f6,stroke-width:2px
    style Flask fill:#34d399,stroke:#10b981,stroke-width:2px
    style GPT fill:#f87171,stroke:#ef4444,stroke-width:2px
    style SR fill:#38bdf8,stroke:#0284c7,stroke-width:2px
    style GUI fill:#a78bfa,stroke:#7c3aed,stroke-width:2px
```

---

## 📂 Directory Structure

```text
Jarvis Virtual Assistant/
├── templates/
│   └── index.html           # Glassmorphic Web GUI Frontend
├── app.py                   # Flask Backend Web Server
├── main.py                  # CLI Terminal Assistant (Voice Only)
├── client.py                # OpenAI testing scratch file
├── musiclibrary.py          # Custom Music Library Tracks Map
├── requirements.txt         # Project Dependency list
├── .env.example             # Environment Variables template
├── .env                     # Local Environment Variables (Ignored by Git)
├── .gitignore               # Files & directories excluded from Git
└── README.md                # Project Documentation
```

---

## 🌟 Key Features

- **Double Interface**: Operate Jarvis via voice commands in the terminal, or use the interactive web browser dashboard.
- **Voice Recognition**: Real-time voice processing using Google Speech Recognition.
- **Text-to-Speech**: Responds back using Google Text-to-Speech (`gTTS`) and `pygame` audio engine.
- **Web Navigation**: Auto-opens sites (Google, YouTube, Facebook, Instagram).
- **Custom Music Library**: Links to custom tracks in `musiclibrary.py` that can be played with a simple command.
- **AI Chat Completion**: Natural language processing powered by OpenAI's `gpt-4o-mini` model.
- **Headlines Feed**: Integration with NewsAPI to fetch and read out top news.

---

## 🚀 Technologies Used

- **Core Logic**: Python 3.13+
- **Backend Framework**: Flask (for web dashboard server)
- **Frontend Design**: Modern HTML5, CSS3 (Glassmorphism, custom animations, dark-mode gradients), Vanilla JavaScript
- **Libraries**:
  - `SpeechRecognition` (for capturing audio)
  - `gTTS` & `pygame` (for voice output generation)
  - `openai` (for conversational intelligence)
  - `python-dotenv` (for secure configuration loading)

---

## 🎯 Future Improvements

We plan to expand Jarvis into a more versatile virtual assistant with the following additions:
- 🌦 **Weather Support**: Live weather reports based on geographical location.
- 📧 **Email Automation**: Compose and send emails using SMTP.
- 📅 **Calendar Integration**: Set, retrieve, and delete calendar meetings.
- 💬 **WhatsApp Automation**: Send messages automatically.
- 🧠 **Memory System**: Context retention across assistant runs.
- 👀 **Vision Support**: Image processing and understanding capabilities.
- 🎙 **Wake Word Detection**: Constant background listening with a wake word like "Jarvis".
- 📂 **File Management**: Open, create, and organize local folders and files via speech.
- 🤖 **Local LLM Support**: Integration with local models (like Llama or Mistral) for offline chat.

---

## ⚙️ Setup & Installation Instructions

Follow these steps to run Jarvis locally:

### 1. Clone the Project
```bash
git clone <your-repository-url>
cd "Jarvis Virtual Assistant"
```

### 2. Set Up a Virtual Environment
It is recommended to run Jarvis in a virtual environment:
```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Dependencies
Install all required libraries using the requirements file:
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
1. Copy `.env.example` to create a local `.env` configuration file:
   ```bash
   copy .env.example .env
   ```
2. Open `.env` and paste your API keys:
   ```env
   OPENAI_API_KEY=your_actual_openai_key_here
   NEWS_API_KEY=your_actual_news_api_key_here
   ```
   *(Note: The `.env` file is excluded from Git, ensuring your API keys never get exposed on GitHub.)*

---

## 💻 Running the Assistant

Jarvis can be run in two modes:

### Option A: Terminal CLI (Voice Only)
Listen and speak directly through the terminal console:
```bash
python main.py
```

### Option B: Web-Based GUI Dashboard
Interact through a beautiful dark-themed web panel:
```bash
python app.py
```
Once the server starts, navigate to `http://127.0.0.1:5000` in your web browser.
