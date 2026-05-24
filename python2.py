from pystray import MenuItem, Icon
from PIL import Image # Pillow library
import logging
# ... (your other imports and code)

def on_click(icon, item):
    if str(item) == "Activate":
        logging.info("Assistant activated via system tray.")
        wishMe()
        while True:
            query = takeCommand().lower()
            # ... (Your existing command processing logic)
            if 'quit' in query or 'exit' in query:
                speak("Goodbye!")
                break
        logging.info("Assistant deactivated.")
    elif str(item) == "Quit":
        icon.stop()  # Stop the icon and exit the script

# Load an image for the system tray icon (replace with your image path)
image = Image.open("path/to/your/icon.png")  # Make sure you have an icon.png file

menu = Menu(MenuItem("Activate", on_click), MenuItem("Quit", on_click)) # Create the menu items

icon = Icon("Voice Assistant", image, "Voice Assistant", menu) # Create the icon

icon.run() # Start the system tray icon and listen for events