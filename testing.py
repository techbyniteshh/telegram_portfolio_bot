import telebot
import os
from dotenv import load_dotenv
from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup


load_dotenv()

bot = telebot.TeleBot(os.getenv("TELEGRAM_BOT_TOKEN"))


def get_btn(text:str, callback_data:str, style:str):
    return InlineKeyboardButton(text=text, callback_data=callback_data, style=style)




menu_keyboard = InlineKeyboardMarkup(row_width=1)
menu_keyboard.add(get_btn("MENU", "menu_callback", "success"))