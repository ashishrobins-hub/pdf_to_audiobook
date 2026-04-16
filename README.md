# PDF to Audiobook Player

A modern graphical user interface (GUI) application built with Python and Tkinter that allows you to easily load PDF files and have them read aloud. 

## Features
- **Load PDFs**: Easily parse and load any PDF file.
- **Audio Playback Control**: Start, pause, or stop playback.
- **Navigation Options**: Select specific pages to begin reading from.
- **Speech Speed Control**: Adjust the playback speed in words per minute (WPM).
- **Modern User Interface**: Apple-style design for smooth user experience.

## Requirements

Ensure you have Python 3.7+ installed.

## Setup

1. Clone the repository.
2. Create and activate a virtual environment (optional but recommended):
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the main application:
```bash
python main.py
```

## Built With
- `pyttsx3` - Text-to-speech conversion library
- `PyPDF2` - PDF manipulation and text extraction library
- `tkinter` - Built-in GUI toolkit for Python
