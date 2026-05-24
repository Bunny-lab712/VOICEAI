from PIL import Image
import logging

try:
    image_path = 'D://projects//VOICEAi//image.jpg'
    print(f"Trying to open image at: {image_path}")  # Debugging print
    image = Image.open(image_path)
    # ... (rest of your code using the image)
except FileNotFoundError:
    logging.error(f"Image file not found at: {image_path}")
    print(f"Error: Image file not found at: {image_path}") # Print for debugging
    # Handle the error, e.g., use a default image or exit
    # Example:
    # image = Image.open("path/to/a/default_icon.png") # Use a default icon
except PIL.UnidentifiedImageError as e:
    logging.error(f"Cannot identify image file: {e}")
    print(f"Error: Cannot identify image file: {e}") # Print for debugging
    # Handle the error, e.g., use a default image or exit
    # Example:
    # image = Image.open("path/to/a/default_icon.png") # Use a default icon
except Exception as e:
    logging.error(f"An error occurred while opening the image: {e}")
    print(f"An error occurred while opening the image: {e}") # Print for debugging
    # Handle the error as needed
    # Example:
    # image = Image.open("path/to/a/default_icon.png") # Use a default icon