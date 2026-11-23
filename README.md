# Shift Finder Bot

A Python automation tool that watches a job portal for newly posted warehouse shifts, opens the first available one, starts the application, and sends instant Telegram and email alerts so the user can finish it right away.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Selenium](https://img.shields.io/badge/Selenium-43B02A?logo=selenium&logoColor=white)
![Telegram](https://img.shields.io/badge/Telegram_Bot_API-26A5E4?logo=telegram&logoColor=white)

## Features

- **Continuous monitoring** of the job search page for every location configured in `job_config.json`.
- **Browser automation with Selenium:** handles the cookie banner and pop-ups, finds a job card, selects a schedule and clicks Apply.
- **Real-time alerts:** status updates go to a Telegram chat through the Bot API, and an email is sent over SMTP (SSL) the moment a job is found.
- **Resilient loop:** detects page-load failures and server timeouts and backs off before retrying, instead of crashing.
- **Configuration and secrets kept out of the code:** locations and preferences live in `job_config.json`, credentials in a `.env` file loaded with `python-dotenv`.
- **Automatic driver management:** `webdriver-manager` downloads a ChromeDriver that matches the installed Chrome.

## How it works

```mermaid
flowchart LR
    A[job_config.json] --> B[main.py]
    B --> C{For each location}
    C --> D[bot.run_bot: Selenium]
    D -->|no job yet| D
    D -->|job found| E[Telegram + email alert]
    E --> F[Select schedule → Apply]
    F --> G[Browser stays open for the user]
```

## Setup

1. Install Python 3.9+ and Google Chrome.
2. Install the dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in your Telegram bot token, chat ID and a Gmail app password.
4. Edit `job_config.json` with your locations and preferences.
5. Run it:
   ```bash
   python main.py
   ```

## Project structure

```
├── main.py            # Loads the config and runs the bot for each location
├── bot.py             # Selenium workflow, Telegram and email notifications
├── job_config.json    # Locations and job preferences
├── .env.example       # Template for credentials
├── requirements.txt
└── gui/assets/        # Notification sounds
```

## Author

**Amin Nekouei** · [LinkedIn](https://www.linkedin.com/in/amin-nekouei) · [GitHub](https://github.com/Amin-nekouei)
