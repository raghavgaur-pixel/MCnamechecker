
---

# 🧱 Minecraft Name Checker (GUI)

A modern dark-mode Minecraft username checker with live progress tracking, ETA estimation, and configurable search parameters.

Built with Python + Tkinter.

---

## ✨ Features

* 🖤 Clean dark mode UI
* ⚙️ Customizable name length
* 🔎 Required character filtering
* `_` optional suffix toggle
* 🔤 Custom character set selection
* ⏱ Adjustable delay between requests
* 📊 Live progress bar
* 🚀 Real-time speed (requests/sec)
* 🕒 Estimated time remaining (ETA)
* 📝 Live log output
* 📁 Automatic result saving

---

## 📂 Output Files

Results are automatically saved inside:

```
results/
├── available.txt
├── taken.txt
```

Available names are logged live in the GUI and saved to `available.txt`.

---

## 🛠 Requirements

* Python 3.8+
* `requests` library

Install dependencies:

```bash
pip install requests
```

---

## ▶️ How To Run

```bash
python mc_name_gui.py
```

---

## ⚙️ Configuration Options

| Option       | Description                                     |
| ------------ | ----------------------------------------------- |
| Length       | Number of characters to generate                |
| Must Include | Only generate names containing these characters |
| Delay        | Delay between API requests (seconds)            |
| Charset      | Character pool used for generation              |
| Add "_"      | Appends underscore at the end                   |

---

## ⚠ Important Notice

This tool uses the Mojang public API.

Excessive scanning or very low delay values may:

* Trigger rate limits (HTTP 429)
* Temporarily block your IP
* Slow down responses

Recommended delay: **1 second or higher**.

---

## 🧠 How It Works

1. Generates all combinations based on selected parameters.
2. Sends requests to Mojang’s API.
3. Interprets response codes:

   * `200` → Name taken
   * `204 / 404` → Name available
4. Updates progress bar and ETA dynamically.
5. Saves results automatically.

---

## 🚀 Optional: Build As EXE (Windows)

If you want to distribute it:

```bash
pip install pyinstaller
pyinstaller --onefile --noconsole mc_name_gui.py
```

Your executable will be inside the `dist/` folder.

---

## 📌 Disclaimer

This project is for educational and research purposes only.
Respect Mojang’s API usage policies.

---

## 💡 Future Improvements (Ideas)

* Resume previous session
* Proxy support
* Async engine mode
* Theme toggle
* Available counter display
* Export statistics panel

---

If you want, I can also generate:

* A professional GitHub project description
* A LICENSE file
* A requirements.txt
* A fancy GitHub banner image
* A versioned release structure

You launching this publicly or just sharing with friends? 😏
