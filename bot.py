import schedule
import time
import pytz
from datetime import datetime
from telegram import Bot
from googleapiclient.discovery import build
from google.oauth2.service_account import Credentials

# === KONFIGURASI ===
TOKEN = "ISI_TOKEN_BOT"          # <- isi token bot kamu
CHAT_ID = -123456789             # <- isi chat ID grup kamu
SHEET_ID = "1Hi7ge2Lz4WQno22dECDznMdOiUtOqka9WIo-k3v4ZIU"
SHEET_NAME = "Sheet1"

SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]
creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)
service = build("sheets", "v4", credentials=creds)

bot = Bot(token=TOKEN)

def ambil_jadwal_harian():
    today = datetime.now(pytz.timezone("Asia/Jakarta")).strftime("%d/%m/%Y")
    range_name = f"{SHEET_NAME}!A:E"
    result = service.spreadsheets().values().get(
        spreadsheetId=SHEET_ID,
        range=range_name
    ).execute()

    rows = result.get("values", [])

    agenda_hari_ini = [row for row in rows if row[0] == today]

    if not agenda_hari_ini:
        return f"Tidak ada agenda untuk tanggal {today}"

    pesan = f"📅 *Agenda Project Ops PeDee - {today}*\n\n"
    for i, row in enumerate(agenda_hari_ini, 1):
        tgl, gedung, agenda, pic, ket = (row + ["", "", "", "", ""])[:5]
        pesan += (
            f"{i}. *{agenda}*\n"
            f"   Gedung : {gedung}\n"
            f"   PIC    : {pic}\n"
            f"   Ket    : {ket}\n\n"
        )

    return pesan

def kirim_jadwal():
    pesan = ambil_jadwal_harian()
    bot.send_message(chat_id=CHAT_ID, text=pesan, parse_mode="Markdown")

schedule.every().day.at("08:30").do(kirim_jadwal)

print("Bot berjalan...")

while True:
    schedule.run_pending()
    time.sleep(1)
