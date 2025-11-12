Liverpool Telegram Bot

This is a small demo Telegram bot that returns information about Liverpool players when you send their name.

Features included in this scaffold:
- /start and /help commands
- Send a player's name (e.g. "Salah") — bot replies with a photo and basic info including goals for Liverpool
- Local dataset in `data/players.json` (easy to replace with an API)

Requirements
- Python 3.8+
- A Telegram bot token (create one with @BotFather) saved in the environment variable `TELEGRAM_TOKEN` or put in a `.env` file.

Channels (required)
 - This bot can require that users subscribe to two Telegram channels before they can use it. To enable this, set the following environment variables in your `.env` file or system environment:
	 - `CHANNEL_1` — e.g. `@yourchannel1` or `yourchannel1`
	 - `CHANNEL_2` — e.g. `@yourchannel2` or `yourchannel2`

 If you don't set these, the bot will not enforce subscriptions. If you set them, the bot will ask users to join both channels before replying with player info.

Quick start (Windows PowerShell):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# set env var for this PowerShell session
$env:TELEGRAM_TOKEN = "<your-token-here>"
python bot.py
```

Then open Telegram and message your bot.

Notes
- The project uses a local JSON dataset with placeholder images. You can replace `data/players.json` with real data or wire a football API.
- Tests: run `pytest` to run unit tests for the player lookup function.

Next steps I can do for you:
- Add live API integration (football-data.org, API-Football) to show real-time goals/fixtures
- Add Uzbek localization
- Deploy the bot and set up periodic match alerts

If you'd like, I can proceed to integrate a live API or add more players/data now.