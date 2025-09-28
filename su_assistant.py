import speech_recognition as sr
import pyttsx3
import datetime
import wikipedia
import webbrowser
import os
import subprocess
import openai
import re

# --- CONFIGURATION ---
# Your OpenAI API Key is placed directly here.
apikey = "sk-...1VMA"
openai.api_key = apikey


# Assistant's name
ASSISTANT_NAME = "Su"

# --- INITIALIZATION ---
engine = pyttsx3.init('sapi5') # Microsoft Speech API (SAPI5)
voices = engine.getProperty('voices')
# You can change the voice by selecting a different index (0 for male, 1 for female)
engine.setProperty('voice', voices[0].id)


# --- CORE FUNCTIONS ---

def speak(audio):
    """Makes the assistant speak the given text."""
    print(f"{ASSISTANT_NAME}: {audio}")
    engine.say(audio)
    engine.runAndWait()


def wish_me():
    """Greets the user based on the current time."""
    hour = datetime.datetime.now().hour
    if 0 <= hour < 12:
        speak("Good Morning!")
    elif 12 <= hour < 18:
        speak("Good Afternoon!")
    else:
        speak("Good Evening!")
    speak(f"I am {ASSISTANT_NAME}. How can I help you today?")


def take_command():
    """Listens for user's command and returns it as text."""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.pause_threshold = 1
        r.energy_threshold = 400 # Adjust this based on your microphone's sensitivity
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=5)
        except sr.WaitTimeoutError:
            print("Listening timed out. No command received.")
            return "None"

    try:
        print("Recognizing...")
        query = r.recognize_google(audio, language='en-in')
        print(f"User said: {query}\n")
    except sr.UnknownValueError:
        speak("Sorry, I did not understand that. Could you please repeat?")
        return "None"
    except sr.RequestError as e:
        speak("Sorry, my speech recognition service is down.")
        print(f"Could not request results from Google Speech Recognition service; {e}")
        return "None"
    except Exception as e:
        print(e)
        speak("I'm having trouble understanding. Please try again.")
        return "None"
    return query.lower()


def ai_chat(prompt, chat_history):
    """Handles conversational chat using OpenAI API."""
    if not apikey:
        return "OpenAI API key is not configured. I cannot process this request."

    chat_history += f"User: {prompt}\n{ASSISTANT_NAME}: "
    try:
        response = openai.Completion.create(
            model="text-davinci-003", # You can use other models like "gpt-3.5-turbo"
            prompt=chat_history,
            temperature=0.7,
            max_tokens=200,
            top_p=1,
            frequency_penalty=0,
            presence_penalty=0,
            stop=[f"\nUser:", f"\n{ASSISTANT_NAME}:"]
        )
        answer = response.choices[0].text.strip()
        chat_history += f"{answer}\n"
        return answer, chat_history
    except Exception as e:
        print(f"Error calling OpenAI: {e}")
        return "I'm having trouble connecting to my brain right now.", chat_history


# --- MAIN EXECUTION ---

if __name__ == "__main__":
    wish_me()
    chat_str = "" # Stores the conversation history for context

    while True:
        query = take_command()

        # Logic for executing tasks based on query
        if 'wikipedia' in query:
            speak('Searching Wikipedia...')
            query = query.replace("wikipedia", "")
            try:
                results = wikipedia.summary(query, sentences=2)
                speak("According to Wikipedia...")
                speak(results)
            except wikipedia.exceptions.PageError:
                speak(f"Sorry, I could not find any results for {query} on Wikipedia.")
            except wikipedia.exceptions.DisambiguationError:
                speak("There are multiple results for this query. Please be more specific.")

        elif 'open youtube' in query:
            speak("Opening YouTube...")
            webbrowser.open("https://youtube.com")

        elif 'open google' in query:
            speak("Opening Google...")
            webbrowser.open("https://google.com")

        elif 'open stack overflow' in query:
            speak("Opening Stack Overflow...")
            webbrowser.open("https://stackoverflow.com")

        elif 'play music' in query:
            # IMPORTANT: Change this path to your music directory
            music_dir = 'E:\\Music' # Example for Windows
            try:
                songs = os.listdir(music_dir)
                if songs:
                    speak("Playing music...")
                    os.startfile(os.path.join(music_dir, songs[0]))
                else:
                    speak("I can't find any songs in your music directory.")
            except FileNotFoundError:
                speak(f"The music directory was not found at {music_dir}. Please check the path.")

        elif 'the time' in query:
            strTime = datetime.datetime.now().strftime("%H:%M:%S")
            speak(f"Sir, the time is {strTime}")

        elif 'open code' in query:
            # IMPORTANT: Ensure VS Code is in your system's PATH
            # Or provide the full path to the executable
            codePath = "C:\\Users\\YourUsername\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe" # Example path
            try:
                speak("Opening Visual Studio Code...")
                subprocess.Popen(codePath)
            except FileNotFoundError:
                speak("I can't find Visual Studio Code. Please make sure the path is correct.")

        elif 'reset chat' in query:
             chat_str = ""
             speak("Chat history has been reset.")

        elif 'bye' in query or 'exit' in query or 'quit' in query:
            speak("Goodbye! It was nice helping you.")
            break

        else:
            # If the command is not a specific task, treat it as a chat
            # Remove the wake word "su" if present to get a cleaner prompt
            clean_prompt = re.sub(r'\b' + ASSISTANT_NAME.lower() + r'\b', '', query, flags=re.IGNORECASE).strip()
            if clean_prompt:
                response, chat_str = ai_chat(clean_prompt, chat_str)
                speak(response)
