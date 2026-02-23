# School Briefing System 🚀

This is a simple automation tool that fetches your latest Google Classroom assignments and important school emails to generate a daily briefing.

## Features

- Fetches unread emails from Gmail (filters for "assignment", "due", etc.)
- Fetches upcoming coursework from Google Classroom
- Generates a text summary for your terminal

## Setup

1. **Install dependencies:**
   ```bash
   pip3 install -r requirements.txt
   ```

2. **Authenticate:**
   Run the auth script once to generate `token.json`.
   ```bash
   python3 auth_test.py
   ```
   (Follow the link, paste the code)

3. **Run the Briefing:**
   ```bash
   python3 main.py
   ```

## Files

- `fetcher.py`: Google API logic
- `parser.py`: Data cleaning
- `summarizer.py`: Text generation
- `reporter.py`: Output handling
- `main.py`: Entry point

## Future Improvements

- Send to Discord via webhook
- Add Calendar integration
- Use AI to summarize email content better
