# VOICEAI - Desktop Voice Assistant 🎙️

VOICEAI is a real-time, locally hosted voice assistant designed to automate system tasks and control desktop applications. Upon execution, the application launches an interactive interface that actively listens for your voice commands and interacts directly with your computer's connected applications and system functions.

## ✨ Features

* **Real-Time Voice Recognition:** Listens and processes voice commands locally without lag.
* **Interactive UI:** Launches an intuitive interface (`index.html` integration) to start and monitor the assistant.
* **System Automation:** Connects to system applications and executes tasks based on specific voice prompts.
* **Standalone Capability:** Can be packaged into an executable using the provided `.spec` configuration for easy deployment.

## 📁 Project Structure

* `bunny_assistant.py` - The main entry point and core logic for the voice assistant.
* `python2.py` / `python3.py` - Supporting Python modules for backend functionality.
* `index.html` - The frontend user interface for the assistant.
* `metadata.csv` - Data storage for assistant configurations or training data.
* `.venv/` - (Local) Python virtual environment containing required dependencies.

## 🚀 Getting Started

### Prerequisites
Make sure you have the following installed on your machine:
* Python 3.8+
* A working microphone connected to your system.

### Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/your-username/VOICEAI.git](https://github.com/your-username/VOICEAI.git)
   cd VOICEAI