"""
mzure Bot (Discord) - Reminder tugas (MVP)
- Prefix: t!
- Reminder channel: #reminder-tugas (configurable by channel name)
- Date format (Indonesia style): D/M/YYYY HH:MM  e.g. 7/10/2025 23:59
- Token must be provided via environment variable DISCORD_TOKEN
"""

import os
import json
import asyncio
from datetime import datetime, timedelta
from discord.ext import commands, tasks
import discord

TASKS_FILE = "tasks.json"
PREFIX = "t!"
REMINDER_CHANNEL_NAME = "reminder-tugas"  # default channel name

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.messages = True

bot = commands.Bot(command_prefix=PREFIX, intents=intents)

DATE_FORMAT = "%d/%m/%Y %H:%M"  # Indonesia style: 7/10/2025 23:59

def load_tasks():
    try:
        with open(TASKS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def save_tasks(tasks):
    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)

def parse_datetime_ind(date_str):
    return datetime.strptime(date_str, DATE_FORMAT)

def format_task(task):
    return f"**{task['id']}. {task['name']}**\nMata Kuliah: {task.get('course','-')}\nDeadline: {task['deadline']}"

@bot.event
async def on_ready():
    print(f"Bot online sebagai {bot.user} (id: {bot.user.id})")
    if not reminder_loop.is_running():
        reminder_loop.start()

@bot.command(name="list")
async def list_tasks(ctx):
    tasks = load_tasks()
    if not tasks:
        await ctx.send("Tidak ada tugas tersimpan.")
        return
    lines = ["Daftar tugas tersimpan:"]
    for t in tasks:
        lines.append(format_task(t))
    await ctx.send("\n\n".join(lines))

@bot.command(name="add")
async def add_task(ctx, *, args: str):
    """
    Usage:
    t!add Nama Tugas | 7/10/2025 23:59 | Mata Kuliah
    """
    parts = [p.strip() for p in args.split("|")]
    if len(parts) < 2:
        await ctx.send("Format salah. Contoh:\n`t!add Nama Tugas | 7/10/2025 23:59 | Mata Kuliah`")
        return
    name = parts[0]
    date_str = parts[1]
    course = parts[2] if len(parts) >= 3 else "-"
    try:
        dt = parse_datetime_ind(date_str)
    except Exception as e:
        await ctx.send(f"Format tanggal salah. Gunakan: D/M/YYYY HH:MM\nContoh: 7/10/2025 23:59\nError: {e}")
        return
    tasks_list = load_tasks()
    next_id = max((t["id"] for t in tasks_list), default=0) + 1
    task = {"id": next_id, "name": name, "deadline": date_str, "course": course}
    tasks_list.append(task)
    save_tasks(tasks_list)
    await ctx.send(f"Tugas ditambahkan:\n{format_task(task)}")

@bot.command(name="remove")
async def remove_task(ctx, id: int):
    tasks_list = load_tasks()
    new = [t for t in tasks_list if t["id"] != id]
    if len(new) == len(tasks_list):
        await ctx.send(f"Tidak ada tugas dengan id {id}.")
        return
    save_tasks(new)
    await ctx.send(f"Tugas dengan id {id} telah dihapus.")

def find_channel_by_name(guild, name):
    for ch in guild.text_channels:
        if ch.name == name:
            return ch
    return None

@tasks.loop(minutes=60)
async def reminder_loop():
    # dijalankan setiap 60 menit
    now = datetime.now()
    tasks_list = load_tasks()
    for guild in bot.guilds:
        ch = find_channel_by_name(guild, REMINDER_CHANNEL_NAME)
        if ch is None:
            continue
        for t in tasks_list:
            try:
                deadline_dt = parse_datetime_ind(t["deadline"])
            except:
                continue
            delta = deadline_dt - now
            # H-1 (lebih tepat: <= 24 jam & > 23 jam) -> kita kirim jika 0 < delta <= 1 day
            if timedelta(hours=23) <= delta <= timedelta(days=1, hours=1):
                # H-1 reminder (formal)
                msg = (
                    "⚠️ **Pengingat Tugas**\n"
                    f"**{t['name']}**\n"
                    f"Mata Kuliah: {t.get('course','-')}\n"
                    f"Deadline: *{t['deadline']}*\n\n"
                    "Harap segera diselesaikan."
                )
                try:
                    await ch.send(msg)
                except Exception as e:
                    print("Gagal kirim H-1:", e)
            # Hari H (deadline hari ini dalam 3 jam ke depan)
            if timedelta(0) <= delta <= timedelta(hours=3):
                msg = (
                    "⚠️ **Pengingat Tugas (HARI INI)**\n"
                    f"**{t['name']}**\n"
                    f"Mata Kuliah: {t.get('course','-')}\n"
                    f"Deadline: *{t['deadline']}*\n\n"
                    "Segera kerjakan / kumpulkan sekarang."
                )
                try:
                    await ch.send(msg)
                except Exception as e:
                    print("Gagal kirim Hari H:", e)

if __name__ == '__main__':
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        print("ERROR: TOKEN tidak ditemukan. Set environment variable DISCORD_TOKEN.")
        print("Contoh (Linux/Mac): export DISCORD_TOKEN='tokenmu'")
        print("Contoh (Windows PowerShell): $env:DISCORD_TOKEN='tokenmu'")
    else:
        bot.run(token)
