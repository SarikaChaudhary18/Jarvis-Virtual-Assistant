import os
import requests
import webbrowser
import speech_recognition as sr
import pygame
from gtts import gTTS
from flask import Flask, render_template, jsonify, request
from openai import OpenAI
from dotenv import load_dotenv

import musiclibrary

# Load environment variables
load_dotenv()

app = Flask(__name__)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

client = OpenAI(api_key=OPENAI_API_KEY)

def speak(text):
    print("Jarvis:", text)
    try:
        tts = gTTS(text)
        tts.save('temp.mp3')
        
        pygame.mixer.init()
        try:
            pygame.mixer.music.load("temp.mp3")
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
        finally:
            pygame.mixer.music.unload()
            pygame.mixer.quit()
            
        if os.path.exists("temp.mp3"):
            os.remove("temp.mp3")
    except Exception as e:
        print(f"Error in text-to-speech: {e}")

def aiProcess(command):
    if not OPENAI_API_KEY:
        return "OpenAI API key is missing. Please check your .env file."
    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are Jarvis, a helpful AI assistant."},
                {"role": "user", "content": command}
            ]
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"OpenAI Error: {str(e)}"

def process_web_command(command):
    command = command.lower().strip()
    response_msg = ""
    action_type = "chat"
    
    if "open google" in command:
        response_msg = "Opening Google"
        webbrowser.open("https://www.google.com")
        action_type = "open_web"
        speak(response_msg)
    elif "open youtube" in command:
        response_msg = "Opening YouTube"
        webbrowser.open("https://www.youtube.com")
        action_type = "open_web"
        speak(response_msg)
    elif "open facebook" in command:
        response_msg = "Opening Facebook"
        webbrowser.open("https://www.facebook.com")
        action_type = "open_web"
        speak(response_msg)
    elif "open instagram" in command:
        response_msg = "Opening Instagram"
        webbrowser.open("https://www.instagram.com")
        action_type = "open_web"
        speak(response_msg)
    elif command.startswith("play "):
        song = command.replace("play", "", 1).strip()
        if song in musiclibrary.music:
            response_msg = f"Playing {song}"
            webbrowser.open(musiclibrary.music[song])
            action_type = "play_music"
            speak(response_msg)
        else:
            response_msg = f"Song '{song}' not found in music library."
            speak(response_msg)
    elif "news" in command:
        action_type = "news"
        # Fetching news summary internally to speak it
        url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={NEWS_API_KEY}"
        try:
            res = requests.get(url)
            if res.status_code == 200:
                articles = res.json().get("articles", [])[:3]
                if articles:
                    headlines = [a["title"] for a in articles]
                    response_msg = "Here are the top headlines. " + " ".join(headlines)
                    speak("Here are the top headlines.")
                    for h in headlines:
                        speak(h)
                else:
                    response_msg = "No news articles found."
                    speak(response_msg)
            else:
                response_msg = "Unable to fetch news from API."
                speak(response_msg)
        except Exception as e:
            response_msg = f"News API Error: {str(e)}"
            speak("Sorry, unable to fetch news.")
    elif "exit" in command:
        response_msg = "Goodbye!"
        action_type = "exit"
        speak(response_msg)
    else:
        response_msg = aiProcess(command)
        speak(response_msg)
        
    return {"command": command, "response": response_msg, "action": action_type}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/news', methods=['GET'])
def get_news():
    if not NEWS_API_KEY or NEWS_API_KEY == "YOUR_NEWS_API_KEY":
        # Fallback news in case key isn't provided/valid
        return jsonify([
            {"title": "Tech Giants Announce Next-Gen AI Collaboration", "source": {"name": "TechNews"}},
            {"title": "Global Climate Summit Reaches Landmark Energy Agreement", "source": {"name": "GlobalReport"}},
            {"title": "New Space Telescope Captures Stunning Remote Galaxy Images", "source": {"name": "SciDaily"}},
            {"title": "Local Youth Soccer Team Wins National Championship", "source": {"name": "LocalSports"}},
            {"title": "Cooking Guide: Top 5 Trends for Home Bakers this Summer", "source": {"name": "TasteLife"}}
        ])
    
    url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={NEWS_API_KEY}"
    try:
        res = requests.get(url)
        if res.status_code == 200:
            articles = res.json().get("articles", [])[:5]
            return jsonify(articles)
        else:
            return jsonify({"error": "Failed to fetch news"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json or {}
    message = data.get("message", "").strip()
    if not message:
        return jsonify({"error": "Message is empty"}), 400
    
    response = aiProcess(message)
    speak(response)
    return jsonify({"response": response})

@app.route('/api/voice-command', methods=['POST'])
def voice_command():
    r = sr.Recognizer()
    try:
        # Check audio input sources
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=0.5)
            audio = r.listen(source, timeout=3, phrase_time_limit=4)
        command = r.recognize_google(audio, language="en-IN")
        result = process_web_command(command)
        return jsonify({"success": True, "data": result})
    except (sr.WaitTimeoutError, sr.UnknownValueError, OSError) as e:
        # Graceful fallback: return error string so the UI can prompt for text fallback
        return jsonify({"success": False, "error": f"Audio device issue or speech unrecognized: {str(e)}"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/music', methods=['GET'])
def get_music():
    return jsonify(list(musiclibrary.music.keys()))

@app.route('/api/play', methods=['POST'])
def play_track():
    data = request.json or {}
    track = data.get("track", "").strip()
    if track in musiclibrary.music:
        webbrowser.open(musiclibrary.music[track])
        speak(f"Playing {track}")
        return jsonify({"success": True, "message": f"Playing {track}"})
    return jsonify({"success": False, "error": "Track not found"}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)
