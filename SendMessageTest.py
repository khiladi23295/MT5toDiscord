import os
import json
import discord
import asyncio
from flask import Flask, request
import threading
import sys

# ======================================================
# Load config.json
# ======================================================
def load_config():
    config_path = os.path.join(os.path.dirname(__file__), "config.json")

    if not os.path.exists(config_path):
        print("❌ ERROR: config.json not found!")
        print("Make sure config.json is in the same folder as the EXE/Python script.")
        sys.exit(1)

    try:
        with open(config_path, "r") as f:
            data = json.load(f)
    except Exception as e:
        print("❌ ERROR: Failed to read config.json:", e)
        sys.exit(1)

    if "token" not in data or "channel_id" not in data:
        print("❌ ERROR: config.json must contain: token, channel_id")
        sys.exit(1)

    if not isinstance(data["channel_id"], int):
        print("❌ ERROR: channel_id must be an integer.")
        sys.exit(1)

    return data["token"], data["channel_id"]


# Load configuration
TOKEN, CHANNEL_ID = load_config()


# ======================================================
# Prepare Discord Client
# ======================================================
intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)


@client.event
async def on_ready():
    print(f"🤖  Bot Logged in as: {client.user.name}")
    print(f"🆔  Bot User ID: {client.user.id}")
    print("📡  Bot is connected and ready.")

# ======================================================
# Flask Web Server
# ======================================================
app = Flask(__name__)

@app.route("/send", methods=["POST"])
def send_message():
    text = request.data.decode("utf-8", errors="replace")

    print("📨 Received from MT5:", text)

    channel = client.get_channel(CHANNEL_ID)
    if channel is None:
        print("❌ ERROR: Channel not found!")
        return {"error": "Channel not found"}, 400

    # Send message to Discord asynchronously
    asyncio.run_coroutine_threadsafe(channel.send(text), client.loop)

    return {"status": "sent"}, 200


def run_flask():
    print("Starting Flask server on http://127.0.0.1:5005 ...")
    app.run(host="127.0.0.1", port=5005)


# ======================================================
# Main Entry
# ======================================================
if __name__ == "__main__":
    # Run Flask in background thread
    threading.Thread(target=run_flask, daemon=True).start()

    # Run Discord bot
    try:
        client.run(TOKEN)
    except Exception as e:
        print("❌ ERROR: Failed to start Discord bot:", e)
        sys.exit(1)
