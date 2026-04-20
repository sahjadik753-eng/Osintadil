#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║         🔥 ADVANCED OSINT BOT – ADIL PAPA JI EDITION 🔥         ║
║              All-in-One OSINT Toolkit with Inline Buttons       ║
║                          Credit: ADIL                           ║
╚══════════════════════════════════════════════════════════════════╝
"""

import os
import requests
import json
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes, ConversationHandler
)
from dotenv import load_dotenv

load_dotenv()

# ========== CONFIG ==========
BOT_TOKEN = os.getenv("BOT_TOKEN", "8625672345:AAGHlK4qjYjhQ2Qn6Qd_x9PKAJrTQBpKpFE")
PHONE_API_KEY = os.getenv("fc7c197e2e7677c0eff68a166e213b02", "")  # Get from numverify.com (free 100/month)

# ========== REAL API FUNCTIONS ==========
def get_ip_info(ip):
    """Real IP geolocation via ip-api.com (free, no key)"""
    try:
        resp = requests.get(f"http://ip-api.com/json/{ip}", timeout=10)
        data = resp.json()
        if data.get('status') == 'success':
            return {
                "ip": data['query'],
                "country": data['country'],
                "region": data['regionName'],
                "city": data['city'],
                "isp": data['isp'],
                "lat": data['lat'],
                "lon": data['lon'],
                "map": f"https://www.google.com/maps?q={data['lat']},{data['lon']}"
            }
        else:
            return {"error": "Invalid IP or not found"}
    except:
        return {"error": "API request failed"}

def get_phone_info(phone):
    """Real phone lookup if API key provided, else demo"""
    if PHONE_API_KEY:
        try:
            url = f"http://apilayer.net/api/validate?access_key={PHONE_API_KEY}&number={phone}"
            resp = requests.get(url, timeout=10)
            data = resp.json()
            if data.get('valid'):
                return {
                    "number": phone,
                    "country": data.get('country_name'),
                    "location": data.get('location'),
                    "carrier": data.get('carrier'),
                    "line_type": data.get('line_type')
                }
            else:
                return {"error": "Invalid number"}
        except:
            return {"error": "API error"}
    else:
        # Mock demo response
        return {
            "number": phone,
            "country": "India (demo)",
            "location": "Mumbai",
            "carrier": "Demo Carrier",
            "note": "For real data, add PHONE_API_KEY in .env (get from numverify.com)"
        }

# ========== DEMO FUNCTIONS (Legal compliance) ==========
def demo_aadhaar(aadhaar):
    return {
        "number": aadhaar,
        "name": "Demo User",
        "dob": "01/01/1990",
        "gender": "Male",
        "note": "⚠️ Real Aadhaar data is NOT accessible via public APIs. This is a demo."
    }

def demo_pan(pan):
    return {
        "number": pan,
        "name": "Demo PAN Holder",
        "dob": "01/01/1985",
        "note": "⚠️ Real PAN data is NOT publicly accessible. This is a demo."
    }

def demo_instagram(username):
    return {
        "username": username,
        "private": True,
        "photo": "NOT ACCESSIBLE (private account)",
        "note": "❌ Accessing private Instagram accounts is illegal and not supported."
    }

def demo_vehicle(reg_number):
    return {
        "registration": reg_number,
        "model": "Demo Vehicle",
        "owner": "Demo Owner",
        "note": "⚠️ Real vehicle data requires government APIs with authorization."
    }

# ========== INLINE KEYBOARDS (Stylish) ==========
def main_menu():
    keyboard = [
        [InlineKeyboardButton("📞 PHONE LOOKUP", callback_data="menu_phone")],
        [InlineKeyboardButton("🌐 IP GEOLOCATION", callback_data="menu_ip")],
        [InlineKeyboardButton("🆔 AADHAAR INFO", callback_data="menu_aadhaar")],
        [InlineKeyboardButton("📄 PAN INFO", callback_data="menu_pan")],
        [InlineKeyboardButton("📸 INSTAGRAM PRIVATE", callback_data="menu_insta")],
        [InlineKeyboardButton("🚗 VEHICLE INFO", callback_data="menu_vehicle")],
        [InlineKeyboardButton("🗺️ IP TO MAP", callback_data="menu_ipmap")],
        [InlineKeyboardButton("❓ HELP / ABOUT", callback_data="menu_help")]
    ]
    return InlineKeyboardMarkup(keyboard)

def back_button():
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔙 BACK TO MENU", callback_data="back_main")]])

# ========== CONVERSATION STATES ==========
PHONE_STATE, IP_STATE, AADHAAR_STATE, PAN_STATE, INSTA_STATE, VEHICLE_STATE, IPMAP_STATE = range(7)

# ========== BOT COMMAND ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "╔══════════════════════════════════════════════════════════╗\n"
        "║      🔥 ADVANCED OSINT BOT – ADIL PAPA JI EDITION 🔥     ║\n"
        "║            All-in-One OSINT Toolkit (Educational)       ║\n"
        "╠══════════════════════════════════════════════════════════╣\n"
        "║  Use the **buttons below** to perform OSINT lookups.    ║\n"
        "║  No typing needed – just click and follow prompts.      ║\n"
        "╠══════════════════════════════════════════════════════════╣\n"
        "║  ⚠️ This bot is for **educational purposes only**.      ║\n"
        "║  Do not use it to violate privacy or laws.              ║\n"
        "╚══════════════════════════════════════════════════════════╝",
        parse_mode="Markdown",
        reply_markup=main_menu()
    )

# ========== CALLBACK HANDLER ==========
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "back_main":
        await query.edit_message_text("🔙 *Returning to main menu*", parse_mode="Markdown", reply_markup=main_menu())
        return ConversationHandler.END

    elif data == "menu_phone":
        await query.edit_message_text(
            "📞 *PHONE LOOKUP*\n\nSend the phone number with country code.\nExample: `+919876543210`",
            parse_mode="Markdown"
        )
        return PHONE_STATE
    elif data == "menu_ip":
        await query.edit_message_text(
            "🌐 *IP GEOLOCATION*\n\nSend an IP address.\nExample: `8.8.8.8`",
            parse_mode="Markdown"
        )
        return IP_STATE
    elif data == "menu_aadhaar":
        await query.edit_message_text(
            "🆔 *AADHAAR INFO (DEMO)*\n\n⚠️ Real Aadhaar data is **not** publicly accessible.\n"
            "Enter any 12-digit number for a **demo response**:",
            parse_mode="Markdown"
        )
        return AADHAAR_STATE
    elif data == "menu_pan":
        await query.edit_message_text(
            "📄 *PAN INFO (DEMO)*\n\n⚠️ Real PAN data is **not** publicly accessible.\n"
            "Enter any 10-character PAN (e.g., `ABCDE1234F`) for a **demo response**:",
            parse_mode="Markdown"
        )
        return PAN_STATE
    elif data == "menu_insta":
        await query.edit_message_text(
            "📸 *INSTAGRAM PRIVATE ACCOUNT (DEMO)*\n\n⚠️ Accessing private accounts is **illegal**.\n"
            "Enter an Instagram username for a **demo response** (no real data):",
            parse_mode="Markdown"
        )
        return INSTA_STATE
    elif data == "menu_vehicle":
        await query.edit_message_text(
            "🚗 *VEHICLE INFO (DEMO)*\n\n⚠️ Real vehicle data requires government APIs.\n"
            "Enter a registration number for a **demo response**:",
            parse_mode="Markdown"
        )
        return VEHICLE_STATE
    elif data == "menu_ipmap":
        await query.edit_message_text(
            "🗺️ *IP TO MAP*\n\nSend an IP address to get a Google Maps link of its approximate location.\nExample: `8.8.8.8`",
            parse_mode="Markdown"
        )
        return IPMAP_STATE
    elif data == "menu_help":
        help_text = (
            "╔══════════════════════════════════════════════════════════╗\n"
            "║                     📖 HELP / ABOUT                      ║\n"
            "╠══════════════════════════════════════════════════════════╣\n"
            "║  🔍 *What this bot can do:*                             ║\n"
            "║  • Phone lookup – real data (if API key provided)       ║\n"
            "║  • IP geolocation – real (free)                         ║\n"
            "║  • IP to map – Google Maps link                         ║\n"
            "║  • Aadhaar / PAN / Instagram / Vehicle – *demo only*    ║\n"
            "║                                                        ║\n"
            "║  ⚠️ *Legal notice:*                                    ║\n"
            "║  Real Aadhaar, PAN, private Instagram, vehicle data    ║\n"
            "║  are **not accessible** via public APIs. This bot      ║\n"
            "║  returns mock responses for educational purposes.      ║\n"
            "║                                                        ║\n"
            "║  🔧 *How to get real phone lookup:*                    ║\n"
            "║  - Sign up at numverify.com (free 100 requests/month)  ║\n"
            "║  - Add `PHONE_API_KEY=your_key` to .env file          ║\n"
            "║                                                        ║\n"
            "║  👑 *Created by ADIL PAPA JI*                          ║\n"
            "╚══════════════════════════════════════════════════════════╝"
        )
        await query.edit_message_text(help_text, parse_mode="Markdown", reply_markup=back_button())
        return ConversationHandler.END

    return ConversationHandler.END

# ========== CONVERSATION HANDLERS ==========
async def phone_lookup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    phone = update.message.text.strip()
    info = get_phone_info(phone)
    if "error" in info:
        text = f"❌ {info['error']}"
    else:
        text = (
            "╔══════════════════════════════════════════╗\n"
            "║         📞 PHONE LOOKUP RESULT           ║\n"
            "╠══════════════════════════════════════════╣\n"
            f"║ Number    : `{info.get('number')}`\n"
            f"║ Country   : {info.get('country')}\n"
            f"║ Location  : {info.get('location')}\n"
            f"║ Carrier   : {info.get('carrier')}\n"
        )
        if "note" in info:
            text += f"║ Note      : {info['note']}\n"
        text += "╚══════════════════════════════════════════╝"
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_menu())
    return ConversationHandler.END

async def ip_lookup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ip = update.message.text.strip()
    info = get_ip_info(ip)
    if "error" in info:
        text = f"❌ {info['error']}"
    else:
        text = (
            "╔══════════════════════════════════════════╗\n"
            "║         🌐 IP GEOLOCATION RESULT         ║\n"
            "╠══════════════════════════════════════════╣\n"
            f"║ IP        : `{info['ip']}`\n"
            f"║ Country   : {info['country']}\n"
            f"║ Region    : {info['region']}\n"
            f"║ City      : {info['city']}\n"
            f"║ ISP       : {info['isp']}\n"
            f"║ Location  : {info['lat']}, {info['lon']}\n"
            "╚══════════════════════════════════════════╝"
        )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_menu())
    return ConversationHandler.END

async def ip_to_map(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ip = update.message.text.strip()
    info = get_ip_info(ip)
    if "error" in info:
        text = f"❌ {info['error']}"
    else:
        text = (
            "╔══════════════════════════════════════════╗\n"
            "║         🗺️ IP TO MAP RESULT              ║\n"
            "╠══════════════════════════════════════════╣\n"
            f"║ IP        : `{info['ip']}`\n"
            f"║ Location  : {info['city']}, {info['country']}\n"
            f"║ Map Link  : [Click Here]({info['map']})\n"
            "╚══════════════════════════════════════════╝"
        )
    await update.message.reply_text(text, parse_mode="Markdown", disable_web_page_preview=True, reply_markup=main_menu())
    return ConversationHandler.END

async def aadhaar_demo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    aadhaar = update.message.text.strip()
    demo = demo_aadhaar(aadhaar)
    text = (
        "╔══════════════════════════════════════════╗\n"
        "║      🆔 AADHAAR INFO (DEMO)              ║\n"
        "╠══════════════════════════════════════════╣\n"
        f"║ Number    : {demo['number']}\n"
        f"║ Name      : {demo['name']}\n"
        f"║ DOB       : {demo['dob']}\n"
        f"║ Gender    : {demo['gender']}\n"
        f"║ Note      : {demo['note']}\n"
        "╚══════════════════════════════════════════╝"
    )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_menu())
    return ConversationHandler.END

async def pan_demo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pan = update.message.text.strip()
    demo = demo_pan(pan)
    text = (
        "╔══════════════════════════════════════════╗\n"
        "║      📄 PAN INFO (DEMO)                  ║\n"
        "╠══════════════════════════════════════════╣\n"
        f"║ PAN Number: {demo['number']}\n"
        f"║ Name      : {demo['name']}\n"
        f"║ DOB       : {demo['dob']}\n"
        f"║ Note      : {demo['note']}\n"
        "╚══════════════════════════════════════════╝"
    )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_menu())
    return ConversationHandler.END

async def insta_demo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    username = update.message.text.strip()
    demo = demo_instagram(username)
    text = (
        "╔══════════════════════════════════════════╗\n"
        "║   📸 INSTAGRAM PRIVATE (DEMO)            ║\n"
        "╠══════════════════════════════════════════╣\n"
        f"║ Username  : @{demo['username']}\n"
        f"║ Private   : {demo['private']}\n"
        f"║ Photo     : {demo['photo']}\n"
        f"║ Note      : {demo['note']}\n"
        "╚══════════════════════════════════════════╝"
    )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_menu())
    return ConversationHandler.END

async def vehicle_demo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reg = update.message.text.strip()
    demo = demo_vehicle(reg)
    text = (
        "╔══════════════════════════════════════════╗\n"
        "║      🚗 VEHICLE INFO (DEMO)              ║\n"
        "╠══════════════════════════════════════════╣\n"
        f"║ Registration: {demo['registration']}\n"
        f"║ Model       : {demo['model']}\n"
        f"║ Owner       : {demo['owner']}\n"
        f"║ Note        : {demo['note']}\n"
        "╚══════════════════════════════════════════╝"
    )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_menu())
    return ConversationHandler.END

# ========== MAIN ==========
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # Conversation handler
    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(button_callback, pattern="^(menu_|back_main)")],
        states={
            PHONE_STATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, phone_lookup)],
            IP_STATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, ip_lookup)],
            IPMAP_STATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, ip_to_map)],
            AADHAAR_STATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, aadhaar_demo)],
            PAN_STATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, pan_demo)],
            INSTA_STATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, insta_demo)],
            VEHICLE_STATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, vehicle_demo)],
        },
        fallbacks=[CommandHandler("cancel", lambda u,c: u.message.reply_text("Cancelled", reply_markup=main_menu()))],
    )
    app.add_handler(conv_handler)
    app.add_handler(CommandHandler("start", start))

    print("🔥 OSINT Bot started. Credit: ADIL PAPA JI")
    app.run_polling()

if __name__ == "__main__":
    main()