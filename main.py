import speech_recognition as sr
import webbrowser
import pyttsx3
import musiclibrary
import requests
from openai import OpenAI
from gtts import gTTS
import pygame
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# -----------------------------
# Initialization
# -----------------------------
r = sr.Recognizer()
engine = pyttsx3.init()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

client = OpenAI(api_key=OPENAI_API_KEY)


def speak_old(text):
    print("Jarvis:", text)
    engine.say(text)
    engine.runAndWait()


def speak(text):
    print("Jarvis:", text)
    tts = gTTS(text)
    tts.save('temp.mp3')
    
    # Initialize pygame mixer
    pygame.mixer.init()
    try:
        # Load MP3 file
        pygame.mixer.music.load("temp.mp3")
        # Play the song
        pygame.mixer.music.play()
        # Keep the program running until the song finishes
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
    finally:
        # Unload music and quit mixer to release the file lock on Windows
        pygame.mixer.music.unload()
        pygame.mixer.quit()
        
    try:
        if os.path.exists("temp.mp3"):
            os.remove("temp.mp3")
    except Exception as e:
        print(f"Error removing temp file: {e}")


def aiProcess(command):
    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "You are Jarvis, a helpful AI assistant."
            },
            {
                "role": "user",
                "content": command
            }
        ]
    )

    return completion.choices[0].message.content


def processCommand(command):
    command = command.lower().strip()

    # -----------------------------
    # Open Websites
    # -----------------------------
    if "open google" in command:
        speak("Opening Google")
        webbrowser.open("https://www.google.com")

    elif "open youtube" in command:
        speak("Opening YouTube")
        webbrowser.open("https://www.youtube.com")

    elif "open facebook" in command:
        speak("Opening Facebook")
        webbrowser.open("https://www.facebook.com")

    elif "open instagram" in command:
        speak("Opening Instagram")
        webbrowser.open("https://www.instagram.com")

    # -----------------------------
    # Play Songs
    # -----------------------------
    elif command.startswith("play "):
        song = command.replace("play", "", 1).strip()

        if song in musiclibrary.music:
            speak(f"Playing {song}")
            webbrowser.open(musiclibrary.music[song])
        else:
            speak("Song not found.")

    # -----------------------------
    # News
    # -----------------------------
    elif "news" in command:

        speak("Fetching today's news.")

        url = (
            f"https://newsapi.org/v2/top-headlines"
            f"?country=us&apiKey={NEWS_API_KEY}"
        )

        try:
            response = requests.get(url)

            if response.status_code == 200:

                data = response.json()

                articles = data.get("articles", [])

                if not articles:
                    speak("No news found.")
                    return

                speak("Here are the top five headlines.")

                for article in articles[:5]:
                    title = article["title"]
                    print(title)
                    speak(title)

            else:
                speak("Unable to fetch news.")

        except Exception as e:
            print(e)
            speak("Something went wrong while fetching news.")

    # -----------------------------
    # Exit
    # -----------------------------
    elif "exit" in command:
        speak("Goodbye!")
        exit()

    # -----------------------------
    # AI Chat
    # -----------------------------
    else:
        try:
            output = aiProcess(command)
            print(output)
            speak(output)

        except Exception as e:
            print(e)
            speak("Sorry, I could not contact OpenAI.")


# -----------------------------
# Main
# -----------------------------
if __name__ == "__main__":

    speak("Initializing Jarvis")

    while True:

        try:

            with sr.Microphone() as source:

                  print("Listening...")

                  r.adjust_for_ambient_noise(source, duration=1)

                  audio = r.listen(
                      source,
                      timeout=5,
                      phrase_time_limit=5
                  )

            command = r.recognize_google(audio, language="en-IN")

            print("You said:", command)

            processCommand(command)

        except sr.UnknownValueError:
            print("Could not understand audio.")

        except sr.WaitTimeoutError:
            print("No speech detected.")

        except sr.RequestError as e:
            print("Speech Recognition Error:", e)

        except Exception as e:
            print("Error:", e)
