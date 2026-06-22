"""
main.py
=======
Entry point for Render (free tier).

Uses pyrofork (maintained Pyrogram fork, Python 3.10+ compatible).
Runs an aiohttp health-check server + the bot in the same asyncio loop.

Keep-alive: Render free tier sleeps after 15 min of no HTTP traffic.
Point UptimeRobot at https://<service>.onrender.com/health every 10 min.
"""

from __future__ import annotations

import asyncio
import logging
import os

from aiohttp import web
from pyrogram import idle

from bot import app, API_ID, API_HASH, BOT_TOKEN, log

PORT = int(os.environ.get("PORT", "8080"))


async def health(_request: web.Request) -> web.Response:
    return web.json_response({"status": "ok"})


async def index(_request: web.Request) -> web.Response:
    return web.Response(text="Bot is running.")


def build_web_app() -> web.Application:
    wa = web.Application()
    wa.router.add_get("/", index)
    wa.router.add_get("/health", health)
    return wa


async def main() -> None:
    if not (API_ID and API_HASH and BOT_TOKEN):
        raise SystemExit(
            "Missing env vars. Set API_ID, API_HASH, and BOT_TOKEN.\n"
            "  API_ID / API_HASH  — https://my.telegram.org\n"
            "  BOT_TOKEN          — @BotFather"
        )

    wa = build_web_app()
    runner = web.AppRunner(wa)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    log.info("Health-check server on port %d", PORT)

    await app.start()
    log.info("Bot online.")

    try:
        await idle()
    finally:
        await app.stop()
        await runner.cleanup()


if __name__ == "__main__":
    logging.basicConfig(
        format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        level=logging.INFO,
    )
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
