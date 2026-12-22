# Orbit Ask

A space-themed question and answer app built with FastAPI, JavaScript and Google Gemini. Pick a suggested question to try a sample answer, or connect Gemini to ask your own.

![Orbit Ask home screen with a ringed planet, prompt editor and three example questions](docs/screenshots/home.jpg)

## Try it locally

[Download the project](https://github.com/tahamrahim0-gif/Orbit-Ask/archive/refs/heads/main.zip) and extract it. Use Python 3.11 or newer.

**Windows** — Double-click `start.bat` with the Python launcher installed. Keep the terminal open while using the app.

**macOS or Linux** — From the extracted folder, run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn main:app
```

Open [127.0.0.1:8000](http://127.0.0.1:8000). Select a question and press **Enter** to send it. **Shift + Enter** adds a line. Press **Stop** to interrupt the response. Use **History** to revisit up to 20 completed answers in this tab. Reloading clears them.

## Connect Gemini

Without a key, the server streams prepared responses for the three suggested questions. The screenshots show this demo running in Chromium.

1. Copy `.env.example` to `.env` beside `main.py`.
2. Set `GEMINI_API_KEY` to your own key. Set `GEMINI_MODEL` to a model available to your account if the default is unavailable.
3. Restart the server and refresh the page. The mode indicator should read **Gemini**.

Keep the key on the server. Never commit your `.env` file. Live mode sends each question separately to Google and may incur usage charges. This local app has no user authentication. Keep it on localhost.

## Screenshots

<table>
<tr><th>Demo answer on desktop</th><th>Light theme on mobile</th></tr>
<tr><td valign="top" width="72%"><img src="docs/screenshots/answer.jpg" alt="A sample explanation of orange sunsets"></td><td width="28%"><img src="docs/screenshots/mobile.jpg" alt="Mobile question editor in light mode"></td></tr>
</table>

## How it works

[main.py](main.py) serves the page and streams newline-delimited JSON from `POST /ask`. [index.html](index.html) renders incoming text, draws the planet on a canvas and remembers the selected theme locally. The planet respects the device’s reduced motion preference.
