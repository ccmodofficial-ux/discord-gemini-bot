import os
import sys
import httpx

TOKEN = os.environ.get("DISCORD_BOT_TOKEN", "")
BASE = "https://discord.com/api/v10"
HEADERS = {
    "Authorization": f"Bot {TOKEN}",
    "Content-Type": "application/json"
}

def get_guilds():
    r = httpx.get(f"{BASE}/users/@me/guilds", headers=HEADERS)
    return r.json()

def get_channels(guild_id):
    r = httpx.get(f"{BASE}/guilds/{guild_id}/channels", headers=HEADERS)
    return r.json()

def get_messages(channel_id, limit=20):
    r = httpx.get(f"{BASE}/channels/{channel_id}/messages?limit={limit}", headers=HEADERS)
    return r.json()

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "guilds"

    if cmd == "guilds":
        guilds = get_guilds()
        if isinstance(guilds, list):
            print("参加中サーバー:")
            for g in guilds:
                print(f"  {g['name']} (id: {g['id']})")
        else:
            print("エラー:", guilds)

    elif cmd == "channels":
        guild_id = sys.argv[2]
        channels = get_channels(guild_id)
        if isinstance(channels, list):
            print(f"チャンネル一覧 (guild: {guild_id}):")
            for c in channels:
                if c.get("type") == 0:  # text channel only
                    print(f"  #{c['name']} (id: {c['id']})")
        else:
            print("エラー:", channels)

    elif cmd == "messages":
        channel_id = sys.argv[2]
        limit = int(sys.argv[3]) if len(sys.argv) > 3 else 20
        messages = get_messages(channel_id, limit)
        if isinstance(messages, list):
            print(f"最新{limit}件のメッセージ:")
            for m in reversed(messages):
                author = m.get("author", {}).get("username", "?")
                content = m.get("content", "")
                print(f"  [{author}]: {content}")
        else:
            print("エラー:", messages)
