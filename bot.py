import os
import sys
import discord
import httpx

DISCORD_TOKEN = os.environ.get("DISCORD_BOT_TOKEN", "")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
AI_CHANNEL_ID = 1509489599779573880  # #ai-chat
GEMINI_MODEL = "gemini-2.5-flash-lite-preview-06-17"

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)

history = []

async def ask_gemini(prompt):
    global history
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    contents = []
    for h in history[-10:]:
        contents.append({"role": h["role"], "parts": [{"text": h["text"]}]})
    contents.append({"role": "user", "parts": [{"text": prompt}]})

    async with httpx.AsyncClient(timeout=30) as c:
        r = await c.post(url, json={
            "contents": contents,
            "systemInstruction": {
                "parts": [{"text": "あなたはフレンドリーなAIアシスタントです。日本語で自然に会話してください。"}]
            }
        })
        data = r.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]

@client.event
async def on_ready():
    print(f"Bot起動: {client.user}", flush=True)

@client.event
async def on_message(message):
    if message.author.bot:
        return
    if message.channel.id != AI_CHANNEL_ID:
        return

    print(f"[{message.author}]: {message.content}", flush=True)

    async with message.channel.typing():
        try:
            reply = await ask_gemini(message.content)
            history.append({"role": "user", "text": message.content})
            history.append({"role": "model", "text": reply})
            await message.channel.send(reply)
            print(f"[Bot]: {reply[:80]}", flush=True)
        except Exception as e:
            print(f"エラー: {e}", flush=True)
            await message.channel.send("エラーが発生しました。もう一度試してください。")

client.run(DISCORD_TOKEN)
