import pyttsx3
import datetime
import speech_recognition as sr
import wikipedia
import webbrowser
import os
import smtplib
import random
import logging
import urllib.parse
import shutil
import psutil 
from pystray import MenuItem, Icon, Menu 
from PIL import Image 
import threading 
import time
import pywhatkit # <--- NEW IMPORT for WhatsApp Automation

# Set up logging for better error tracking
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- Configuration Section ---
# ⚠️ SECURITY WARNING: Never hardcode sensitive credentials like email passwords here.

CONFIG = {
    # Voice settings
    "VOICE_INDEX": 0, 
    # Application paths (UPDATE THESE WITH YOUR ACTUAL PATHS!)
    "CODE_PATH": "C:\\Users\\hp\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe", # Example VS Code path
    # New: Default path to open when the user says \"open my storage\" or similar
    "DEFAULT_EXPLORER_PATH": 'C:\\Users\\hp\\Documents', # Example: Your Documents folder
    # Email credentials (Replace with environment variables in a real app)
    "SENDER_EMAIL": os.environ.get('BUNNY_EMAIL', 'bunnys2243@gmail.com'),
    "EMAIL_PASSWORD": os.environ.get('BUNNY_PASS', 'YOUR_APP_PASSWORD_HERE'),
    "RECIPIENT_EMAIL": "srikantharige69@gmail.com" # Default recipient
}

# --- WhatsApp Contact Configuration (MANUAL ENTRY REQUIRED) ---
# IMPORTANT: Due to privacy restrictions, Python CANNOT automatically read your WhatsApp contact list.
# You MUST define your contacts manually below (Name: Phone_Number_with_Country_Code).
CONTACTS = {
    # FORMAT: "contact_name_for_voice_command": "full_phone_number_with_country_code",
    "mom": "+919492053611",    # Example: India (+91)
    "jane doe": "+919494608408",  
    "john smith": "+919652760711", 
    "work group": "HsGGq61jd7gBRPk93tzdFy" # Example Group ID (must be the group invite link ID)
}
# --- End Configuration Section ---


# Initialize the speech engine (only once)
engine = pyttsx3.init('sapi5')
voices = engine.getProperty('voices')
if CONFIG["VOICE_INDEX"] < len(voices):
    engine.setProperty('voice', voices[CONFIG["VOICE_INDEX"]].id)
else:
    logging.warning("Configured voice index out of range. Using default voice.")

def speak(audio):
    """Speaks the provided text."""
    try:
        engine.say(audio)
        engine.runAndWait()
    except Exception as e:
        logging.error(f"Error during speech output: {e}")

def wishMe():
    """Greets the user based on the time of day."""
    hour = datetime.datetime.now().hour
    if 0 <= hour < 12:
        speak("Good Morning!")
    elif 12 <= hour < 18:
        speak("Good Afternoon!")
    else:
        speak("Good Evening!")
    
def take_command():
    """Takes microphone input and returns a string command."""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.pause_threshold = 1 # seconds of non-speaking before a phrase is considered complete
        r.adjust_for_ambient_noise(source, duration=0.5) # Dynamic noise reduction
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=10)
        except sr.WaitTimeoutError:
            print("No speech detected.")
            return None
        
    try:
        print("Recognizing...")    
        # Use a higher confidence threshold for complex parsing like WhatsApp messages
        query = r.recognize_google(audio, language='en-in') 
        print(f"User said: {query}\n")
    except sr.UnknownValueError:
        print("Sorry, I did not catch that.")
        return None
    except sr.RequestError as e:
        print(f"Could not request results from Google Speech Recognition service; {e}")
        return None
    except Exception as e:
        logging.error(f"An unexpected error occurred in take_command: {e}")
        return None
    
    return query

# --- New WhatsApp Functions ---

def get_recipient_info(query):
    """Tries to find a contact and extract the message from the query."""
    query = query.lower()
    recipient_number = None
    recipient_name = None
    message_content = ""

    # 1. Find a recipient name based on dictionary keys
    for name, number in CONTACTS.items():
        # Check for full name or short/partial match
        # This uses simple containment for flexible matching, e.g., 'mom' in 'send message to mom'
        name_parts = name.split()
        if name in query or any(part in query for part in name_parts):
            recipient_number = number
            recipient_name = name
            break

    if recipient_number:
        # 2. Try to extract the message
        # Look for common trigger phrases like 'saying', 'message is', 'text', 'say'
        # The user requested 'saying' specifically
        message_triggers = ["saying", "message is", "text is", "say"]

        # Sort triggers by length to prioritize more specific phrases
        message_triggers.sort(key=len, reverse=True)

        for trigger in message_triggers:
            if trigger in query:
                # Find the index of the trigger and take everything after it
                start_index = query.find(trigger) + len(trigger)
                message_content = query[start_index:].strip()
                if message_content and not message_content.lower().startswith('this'): # Avoid cases like 'say this'
                     break
                else:
                     message_content = ""

        # Remove the recipient name/number from the message if it was mistakenly included
        if message_content and recipient_name:
            message_content = message_content.replace(recipient_name, "").strip()
            
        # Clean up common residual words like 'to'
        if message_content.lower().startswith('to'):
             message_content = message_content[2:].strip()

        return recipient_name, recipient_number, message_content
    
    return None, None, None

def confirm_action(prompt):
    """Asks for confirmation and listens for 'yes send' or 'send it'."""
    speak(prompt)
    time.sleep(1) # Give a moment for the user to hear the prompt
    response = take_command() # Listen again

    # The user specifically requested asking "Bunny should I say this or not" and waiting for "yes send"
    if response and ('yes send' in response.lower() or 'send it' in response.lower() or 'yes' in response.lower()):
        return True
    return False


def send_whatsapp_message_command(query):
    """Parses the WhatsApp command, verifies, and sends the message via pywhatkit."""
    recipient_name, recipient_number, message = get_recipient_info(query)

    if not recipient_number:
        speak("I couldn't find that contact in my list. Please check the name in the CONTACTS dictionary and try again.")
        return
    
    if not message:
        speak(f"I found {recipient_name} but I couldn't clearly identify the message. Please try saying, 'send message to {recipient_name} saying [your message]'.")
        return

    # Verification step: "Bunny, should I say this or not?"
    verification_prompt = f"I have the message, '{message}', for {recipient_name}. Bunny, should I say this or not?"

    if confirm_action(verification_prompt):
        speak(f"Affirmative. Sending '{message}' to {recipient_name} now. I will open your default browser to WhatsApp Web in a few seconds.")

        try:
            # pywhatkit will open a browser tab to WhatsApp Web logged in on the laptop
            # Note: pywhatkit.sendwhatmsg_instantly(phone_no, message, wait_time=20, tab_close=True, close_time=3)
            # Using the simplest form. You need to ensure the browser is logged in and is the primary focused window.
            pywhatkit.sendwhatmsg_instantly(recipient_number, message)
            
            speak(f"WhatsApp Web process started for {recipient_name}. Please check your browser to confirm the message is sent.")

        except Exception as e:
            speak(f"Sorry, there was an error initiating the WhatsApp message process.")
            logging.error(f"PyWhatKit error: {e}")
    else:
        speak("Understood. I have cancelled the WhatsApp message request.")


# --- Existing Helper Functions (Kept for Context) ---

def sendEmail(to, content):
    """Sends an email using the configured SMTP server."""
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.ehlo()
        server.starttls()
        # Ensure you use an App Password if using Gmail 2FA
        server.login(CONFIG["SENDER_EMAIL"], CONFIG["EMAIL_PASSWORD"])
        server.sendmail(CONFIG["SENDER_EMAIL"], to, content)
        server.close()
        return True
    except Exception as e:
        logging.error(f"Error sending email: {e}")
        return False

def open_explorer_path(path):
    """Opens a specified file path in the system's file explorer."""
    try:
        os.startfile(path)
        speak(f"Opening {os.path.basename(path)}")
    except FileNotFoundError:
        speak("Sorry, I could not find that file path.")
        logging.error(f"File path not found: {path}")
    except Exception as e:
        speak("An error occurred while trying to open the path.")
        logging.error(f"Error opening path: {e}")

def check_process_status(process_name):
    """Checks if a process is running."""
    for proc in psutil.process_iter(['name']):
        if proc.info['name'] == process_name:
            return True
    return False

# --- Main Assistant Logic ---

def activate_assistant():
    """Main function containing the assistant's command loop."""
    # Ensure the assistant gives a greeting when activated
    if 'Bunny Assistant' in icon.title: # Check if running via tray
         # Only wish once if activated via tray
        if icon.menu.items[0].text == "Assistant Active": 
            pass # Already greeted
        else:
            wishMe()
    else:
        # If running in fallback mode
        wishMe()

    speak("I am now listening. How can I help you?")

    while True:
        query = take_command()
        
        # Check if the assistant is still running (important for system tray stop)
        if not threading.main_thread().is_alive() or icon.menu.items[0].text != "Assistant Active":
            break # Exit loop if stopped externally
            
        if query is None:
            continue
        
        query = query.lower()

        # --- New WhatsApp Command Handling ---
        if 'send message' in query or 'send whatsapp' in query or 'open whatsapp and send message' in query:
            send_whatsapp_message_command(query)
            continue # Go back to listening

        # --- Existing Commands ---

        elif 'wikipedia' in query:
            try:
                speak('Searching Wikipedia...')
                query = query.replace("wikipedia", "")
                results = wikipedia.summary(query, sentences=2)
                speak("According to Wikipedia")
                print(results)
                speak(results)
            except wikipedia.exceptions.PageError:
                 speak("Sorry, I couldn't find a Wikipedia page for that topic.")
            except Exception as e:
                speak("An error occurred while searching Wikipedia.")
                logging.error(f"Wikipedia error: {e}")


        elif 'open youtube' in query:
            webbrowser.open("https://www.youtube.com")
            speak("Opening YouTube")

        elif 'open google' in query:
            webbrowser.open("https://www.google.com")
            speak("Opening Google")

        elif 'open stackoverflow' in query:
            webbrowser.open("https://stackoverflow.com")
            speak("Opening Stack Overflow")  

        elif 'search for' in query:
            search_query = query.replace("search for", "").strip()
            if search_query:
                encoded_query = urllib.parse.quote_plus(search_query)
                webbrowser.open(f"https://www.google.com/search?q={encoded_query}")
                speak(f"Searching Google for {search_query}")
            else:
                speak("What would you like me to search for?")

        elif 'play music' in query or 'play song' in query:
            # Assumes music files are in a specific directory
            music_dir = 'D:\\Non Critical\\songs\\Favorite Songs' # <--- UPDATE THIS PATH
            if os.path.isdir(music_dir):
                songs = [f for f in os.listdir(music_dir) if f.endswith(('.mp3', '.wav', '.flac'))]
                if songs:
                    os.startfile(os.path.join(music_dir, random.choice(songs)))
                    speak("Playing music")
                else:
                    speak("I found the music directory but it's empty.")
            else:
                 speak("The music directory path is not set correctly in the code.")


        elif 'the time' in query:
            strTime = datetime.datetime.now().strftime("%I:%M %p")
            speak(f"Sir, the time is {strTime}")

        elif 'open code' in query:
            try:
                os.startfile(CONFIG["CODE_PATH"])
                speak("Opening VS Code")
            except FileNotFoundError:
                speak("The code editor path is incorrect. Please update CODE_PATH in the configuration.")

        elif 'open my storage' in query or 'open documents' in query or 'open files' in query:
            open_explorer_path(CONFIG["DEFAULT_EXPLORER_PATH"])

        elif 'email to' in query:
            try:
                speak("What should I say?")
                content = take_command()
                # Assuming the user wants to send to the default recipient for simplicity in a demo
                to = CONFIG["RECIPIENT_EMAIL"] 
                
                if content:
                    speak(f"Are you sure you want to send this email: {content}?")
                    confirm = take_command()
                    if confirm and 'yes' in confirm.lower():
                        if sendEmail(to, content):
                            speak("Email has been sent!")
                        else:
                            speak("Sorry, I am unable to send the email right now. Please check your credentials.")
                    else:
                        speak("Email sending cancelled.")
                else:
                    speak("I didn't catch the content of the email. Cancelling.")
            except Exception as e:
                speak("Sorry, I am unable to send the email right now.")
                logging.error(f"Email command error: {e}")

        elif 'who are you' in query:
            speak("I am Bunny Assistant, a voice-controlled desktop assistant created by your friend.")
        
        elif 'how are you' in query:
            speak("I am great, thank you for asking!")

        elif 'exit' in query or 'stop listening' in query:
            speak("Goodbye!")
            if threading.main_thread().is_alive(): # If running via tray
                # This will be handled by the tray icon click, just exit the loop here
                break 
            else:
                 # If running in fallback mode
                 sys.exit() 
        else:
             # speak("I didn't understand that command. Please try again.")
             pass # Remain silent if command is not recognized to avoid chatter


# --- System Tray Logic ---

def on_click(icon, item):
    """Handles system tray menu clicks."""
    global current_thread
    
    if str(item) == "Activate Assistant":
        # Change menu to show active state
        icon.menu = Menu(
            MenuItem("Assistant Active", None, enabled=False),
            MenuItem("Quit", on_click)
        )
        
        # Start the main assistant logic in a new thread
        current_thread = threading.Thread(target=activate_assistant)
        current_thread.daemon = True
        current_thread.start()
        
    elif str(item) == "Assistant Active":
        # Deactivate
        speak("Deactivating assistant.")
        # Change menu to show inactive state
        icon.menu = Menu(
            MenuItem("Activate Assistant", on_click), 
            MenuItem("Quit", on_click)
        )
        # Note: activate_assistant loop will break when checking the menu item text.
        
    elif str(item) == "Quit":
        icon.stop() 


if __name__ == "__main__":
    
    # --- System Tray Setup ---
    
    # Global to hold the current assistant thread
    current_thread = None 
    
    initial_menu = Menu(
        MenuItem("Activate Assistant", on_click), 
        MenuItem("Quit", on_click)
    )
    
    # Path to your icon image
    image_path = 'D://projects//VOICEAi//icon.jpeg' # <--- UPDATE THIS PATH
    
    try:
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Icon file not found at: {image_path}")
            
        image = Image.open(image_path)
        icon = Icon("Voice Assistant", image, "Bunny Assistant", initial_menu)
        print("Bunny Assistant is running in the system tray. Click 'Activate Assistant' to start listening.")
        icon.run() 
        
    except FileNotFoundError as e:
        logging.error(f"Image error: {e}")
        print(f"Error: Icon file not found. Please check the path: {image_path}")
        print("Starting assistant immediately without tray icon (press Ctrl+C to stop).")
        # Fallback to direct activation if icon fails
        import sys
        activate_assistant() 
    except Exception as e:
        logging.error(f"An error occurred during system tray initialization: {e}")
