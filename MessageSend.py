import os
import sys
import json
import discord
import asyncio
from flask import Flask, request
import threading


# ======================================================
# Utility: Pause so EXE does not close immediately on error
# ======================================================
def pause_and_exit():
    try:
        input("\nPress Enter to exit...")
    except:
        pass
    sys.exit(1)


# ======================================================
# Resolve the folder where EXE/Python script lives
# ======================================================
def get_base_path():
    if getattr(sys, 'frozen', False):      # Running as EXE
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))   # Running as .py


# ======================================================
# Load config.json
# ======================================================
def load_config():
    config_path = os.path.join(get_base_path(), "config.json")

    if not os.path.exists(config_path):
        print("❌ ERROR: config.json not found in:")
        print("    ", config_path)
        return pause_and_exit()

    try:
        with open(config_path, "r") as f:
            data = json.load(f)
    except Exception as e:
        print("❌ ERROR reading config.json:", e)
        return pause_and_exit()

    # Validate config fields
    if "token" not in data or "channel_id" not in data:
        print("❌ ERROR: config.json must contain: token, channel_id")
        return pause_and_exit()

    if not isinstance(data["channel_id"], int):
        print("❌ ERROR: channel_id must be an integer")
        return pause_and_exit()

    return data["token"], data["channel_id"]


# Load config
TOKEN, CHANNEL_ID = load_config()


# ======================================================
# Discord Client
# ======================================================
intents = discord.Intents.default()
client = discord.Client(intents=intents)


@client.event
async def on_ready():
    print(f"Bot ready → Logged in as {client.user.name} (ID: {client.user.id})")


# ======================================================
# Flask Web Server
# ======================================================
app = Flask(__name__)

@app.route("/send", methods=["POST"])
def send_message():
    text = request.data.decode("utf-8", errors="replace")

    channel = client.get_channel(CHANNEL_ID)
    if channel is None:
        return {"error": "Channel not found"}, 400

    asyncio.run_coroutine_threadsafe(channel.send(text), client.loop)
    return {"status": "sent"}, 200


def run_flask():
    try:
        app.run(host="127.0.0.1", port=5005)
    except Exception as e:
        print("❌ Flask error:", e)
        pause_and_exit()


# ======================================================
# Main Entry
# ======================================================
if __name__ == "__main__":

    # Start Flask web server in background
    threading.Thread(target=run_flask, daemon=True).start()

    # Start Discord bot
    try:
        client.run(TOKEN)
    except Exception as e:
        print("❌ ERROR: Discord bot failed:", e)
        pause_and_exit()