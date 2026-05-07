import speech_recognition as sr
import pyttsx3
import webbrowser
import os
import datetime
import json
import subprocess
from openai import OpenAI

# =========================
# SAFE OPENAI SETUP
# =========================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = None
ai_enabled = False

if OPENAI_API_KEY:
    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        ai_enabled = True
    except Exception as e:
        print("OpenAI setup error:", e)

# =========================
# VOICE SETUP
# =========================
engine = pyttsx3.init()
engine.setProperty("rate", 170)
engine.setProperty("volume", 1.0)

voices = engine.getProperty("voices")
if voices:
    engine.setProperty("voice", voices[0].id)

MEMORY_FILE = "jarvis_memory.json"


def speak(text):
    print(f"Jarvis: {text}")
    engine.say(text)
    engine.runAndWait()


def listen(timeout=6, phrase_time_limit=8):
    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            print("🎤 Listening...")
            recognizer.adjust_for_ambient_noise(source, duration=0.6)
            audio = recognizer.listen(
                source,
                timeout=timeout,
                phrase_time_limit=phrase_time_limit
            )

        command = recognizer.recognize_google(audio, language="en-IN")
        command = command.lower().strip()
        print("You:", command)
        return command

    except sr.WaitTimeoutError:
        return ""
    except sr.UnknownValueError:
        return ""
    except Exception as e:
        print("Mic error:", e)
        return ""


def ask_ai(question):
    if not ai_enabled:
        return "AI brain is not connected. Please set your OpenAI API key."

    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=f"You are Jarvis, a helpful desktop assistant. Reply short and clear. User asked: {question}"
        )
        return response.output_text

    except Exception as e:
        print("AI error:", e)
        return "AI error. Please check your API key, internet, or model name."


def save_memory(key, value):
    data = {}

    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r") as file:
                data = json.load(file)
        except Exception:
            data = {}

    data[key] = value

    with open(MEMORY_FILE, "w") as file:
        json.dump(data, file, indent=4)


def read_memory():
    try:
        with open(MEMORY_FILE, "r") as file:
            return json.load(file)
    except Exception:
        return {}


def open_app(app_name):
    apps = {
        "notepad": "notepad",
        "calculator": "calc",
        "cmd": "cmd",
        "command prompt": "cmd",
        "chrome": "start chrome",
        "vs code": "code",
        "vscode": "code",
        "paint": "mspaint",
        "file explorer": "explorer"
    }

    for name, command in apps.items():
        if name in app_name:
            speak(f"Opening {name}")
            os.system(command)
            return True

    return False


def search_google(query):
    query = query.replace("search", "").replace("google", "").strip()
    if query:
        speak("Searching Google")
        webbrowser.open(f"https://www.google.com/search?q={query}")
    else:
        speak("What should I search?")


def search_youtube(query):
    query = query.replace("search", "").replace("youtube", "").strip()
    if query:
        speak("Searching YouTube")
        webbrowser.open(f"https://www.youtube.com/results?search_query={query}")
    else:
        webbrowser.open("https://youtube.com")
        speak("Opening YouTube")


def run_command(command):
    if not command:
        return

    # Websites
    if "open youtube" in command:
        speak("Opening YouTube")
        webbrowser.open("https://youtube.com")

    elif "open google" in command:
        speak("Opening Google")
        webbrowser.open("https://google.com")

    elif "open github" in command:
        speak("Opening GitHub")
        webbrowser.open("https://github.com")

    elif "open linkedin" in command:
        speak("Opening LinkedIn")
        webbrowser.open("https://linkedin.com")

    # Search
    elif "search youtube" in command:
        search_youtube(command)

    elif "search google" in command or command.startswith("search"):
        search_google(command)

    # Apps
    elif command.startswith("open"):
        app = command.replace("open", "").strip()
        if not open_app(app):
            speak("App not found. I can open Notepad, Chrome, VS Code, CMD, Calculator, Paint, and File Explorer.")

    # Time / Date
    elif "time" in command:
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The time is {current_time}")

    elif "date" in command:
        today = datetime.datetime.now().strftime("%d %B %Y")
        speak(f"Today is {today}")

    # Memory
    elif command.startswith("remember"):
        note = command.replace("remember", "").strip()
        if note:
            save_memory("note", note)
            speak("Okay sir, I remembered it.")
        else:
            speak("Please tell me what to remember.")

    elif "what do you remember" in command:
        memory = read_memory()
        if memory:
            speak("I remember " + str(memory))
        else:
            speak("I do not remember anything yet.")

    # Coding mode
    elif "write code" in command or "coding mode" in command:
        speak("Tell me what code you want.")
        problem = listen()

        if problem:
            code = ask_ai("Write clean Python code for: " + problem)
            print("\n========== AI CODE ==========\n")
            print(code)
            print("\n=============================\n")
            speak("Code generated. Please check the screen.")
        else:
            speak("I did not hear the coding problem.")

    # System commands
    elif "clear screen" in command:
        os.system("cls")
        speak("Screen cleared.")

    elif "shutdown" in command:
        speak("Shutdown command detected. For safety, I will not shutdown automatically.")

    elif "restart" in command:
        speak("Restart command detected. Please do it manually for safety.")

    elif "stop" in command or "exit" in command or "quit" in command:
        speak("Goodbye sir.")
        exit()

    # AI Chat
    else:
        answer = ask_ai(command)
        speak(answer)


# =========================
# MAIN PROGRAM
# =========================
speak("Pro Jarvis online. Say hey Jarvis, or give a direct command.")

wake_words = ["hey jarvis", "jarvis", "jarvik", "jarwis", "service"]

while True:
    command = listen()

    if command == "":
        continue

    if any(word in command for word in wake_words):
        speak("Yes sir.")
        command = listen()

    run_command(command)