import os
import telebot
import data_managment
import msg_library
from dotenv import load_dotenv
from telebot.types import ReplyKeyboardMarkup
from telebot.apihelper import ApiTelegramException
from telebot.types import InlineKeyboardButton,InlineKeyboardMarkup

load_dotenv()

admin_id = int(os.getenv("ADMIN_ID", 0))
bot = telebot.TeleBot(token=os.getenv("TELEGRAM_BOT_TOKEN"))

print("Bot started successfully..!")

def get_btn(text, callback_data, style):
    return InlineKeyboardButton(text=text, callback_data=callback_data, style=style)

# BACK KEYBOARD

back_keyboard = InlineKeyboardMarkup(row_width=2)
back_keyboard.add(
    get_btn("Home", "home_callback", "primary"),
    get_btn("Menu", "menu_callback", "primary")
)

# MENU KEYBOARD

menu_keyboard = InlineKeyboardMarkup(row_width=1)
menu_keyboard.add(
    get_btn("Menu", "menu_callback", "primary")
)

# MENU LIST KEYBOARD

menu_list_keyboard = InlineKeyboardMarkup(row_width=1)
menu_list_keyboard.add(
    get_btn("General Button", "general_callback", "danger"),
    get_btn("Developer Zone", "developer_zone_callback", "success"),
    get_btn("Cyber Security", "cybersecurity_callback", "danger"), 
    get_btn("AI and automation", "ai_automation_callback", "success"), 
    get_btn("Learning Resources", "learning_resources_callback", "danger"), 
    get_btn("Developer Utility", "developer_utility_callback", "success"),
    get_btn("Community", "community_callback", "danger"),
    get_btn("Support", "support_callback", "success"),
    get_btn("Home", "home_callback", "primary")
)

# GENERAL KEYBOARD

general_keyboard = InlineKeyboardMarkup(row_width=1)
general_keyboard.add(
    get_btn("Menu", "menu_callback", "success"), 
    get_btn("Help", "help_callback", "danger"), 
    get_btn("About", "about_callback", "success"),
    get_btn("Home", "home_callback", "primary")
)

# DEVELOPER ZONE KEYBOARD

developer_zone_keyboard = InlineKeyboardMarkup(row_width=1)
developer_zone_keyboard.add(
    get_btn("Languages", "language_callback", "success"),
    get_btn("Roadmaps", "roadmap_callback", "danger"),
    get_btn("Snippets", "snippets_callback", "success"),
    get_btn("Projects", "project_callback", "danger"),
    get_btn("Home", "home_callback", "primary"),
    get_btn("Menu", "menu_callback", "primary"),
)

# CYBERSECURITY KEYBOARD

cyber_security_keyboard = InlineKeyboardMarkup(row_width=1)
cyber_security_keyboard.add(
    get_btn("CyberSecurity", "cyber_security_callback", "success"),
    get_btn("Ethical Hacking", "ethicalHacking_callback", "danger"),
    get_btn("Security Tools", "security_tools_callback", "success"),
    get_btn("Home", "home_callback", "primary"),
    get_btn("Menu", "menu_callback", "primary"),
    get_btn("CTF", "ctf_callback", "danger"),
)

# AI and AUTOMATION KEYBOARD

ai_and_automation_keyboard = InlineKeyboardMarkup(row_width=1)
ai_and_automation_keyboard.add(
    get_btn("AI", "ai_callback", "success"),
    get_btn("AI Tools", "aitools_callback", "danger"),
    get_btn("Prompts", "prompts_callback", "success"),
    get_btn("Automation", "automation_callback", "danger"),
    get_btn("Home", "home_callback", "primary"),
    get_btn("Menu", "menu_callback", "primary"),                
)

# 📚 LEARNING RESOURCES KEYBOARD

learning_resources_keyboard = InlineKeyboardMarkup(row_width=1)
learning_resources_keyboard.add(
    get_btn("Resources", "resources_callback", "success"),
    get_btn("Courses", "courses_callback", "danger"),
    get_btn("Ebooks", "ebooks_callback", "success"),
    get_btn("Cheatsheets", "cheatsheets_callback", "danger"),
    get_btn("Home", "home_callback", "primary"),
    get_btn("Menu", "menu_callback", "primary"),
)


# 🛠️ DEV UTILITIES KEYBOARD

dev_utilities_keyboard = InlineKeyboardMarkup(row_width=1)
dev_utilities_keyboard.add(
    get_btn("JSON", "json_callback", "success"),
    get_btn("Base64", "base64_callback", "danger"),
    get_btn("UUID", "uuid_callback", "success"),
    get_btn("Timestamp", "timestamp_callback", "danger"),
    get_btn("Home", "home_callback", "primary"),
    get_btn("Menu", "menu_callback", "primary"),
)


# 🌐 COMMUNITY KEYBOARD

community_keyboard = InlineKeyboardMarkup(row_width=1)
community_keyboard.add(
    get_btn("Community", "community_callback", "success"),
    get_btn("Updates", "updates_callback", "danger"),
    get_btn("Events", "events_callback", "success"),
    get_btn("Home", "home_callback", "primary"),
    get_btn("Menu", "menu_callback", "primary"),
)


# 👨‍💻 SUPPORT KEYBOARD

support_keyboard = InlineKeyboardMarkup(row_width=1)
support_keyboard.add(
    get_btn("Developer", "developer_callback", "success"),
    get_btn("Contact", "contact_callback", "danger"),
    get_btn("Feedback", "feedback_callback", "success"),
    get_btn("Home", "home_callback", "primary"),
    get_btn("Menu", "menu_callback", "primary"),
)



CHANNEL_ID = "-1003952932528" 

def is_user_in_channel(user_id):
    try:
        member = bot.get_chat_member(CHANNEL_ID, user_id)
        # Valid statuses for users currently in the channel
        return member.status in ["creator", "administrator", "member", "restricted"]
    except ApiTelegramException:
        # Raised when the user has never joined or the bot lacks admin rights
        return False


    
@bot.message_handler(commands=['start', 'help', 'menu', 'about'])
def begin_bot(message):
    text = message.text.split('@')[0]  # Strips @BotUsername if used in a group
    if is_user_in_channel(message.from_user.id):
        bot.reply_to(message, "Welcome! You are subscribed to the channel.")
    
        if text == '/start':
        
            print(message.chat.id)
            bot.send_message(
                message.chat.id,
                msg_library.wlcm_msg,
                parse_mode='html',
                message_effect_id='5159385139981059251',
                reply_markup=menu_keyboard
            )
        elif text == '/help':
            bot.send_message(
                message.chat.id,
                msg_library.help_msg,
                parse_mode='html',
                message_effect_id='5159385139981059251'
            )

    else:
        bot.send_message(message.chat.id, "You are still not joined our channel, please join our channel @tech_by_niteshh0")    


# Callbacks handling in telegram Bot

@bot.callback_query_handler(func=lambda call: True)
def check_callback(call):
    if call.data == "menu_callback":
        bot.answer_callback_query(call.id)  # Stops the button loading spinner
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,           # ✅ Use chat.id, not call.id
            msg_library.menu_text,
            reply_markup=menu_list_keyboard,
            parse_mode='html'
        )

    elif call.data == "general_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.general_cmd,
            reply_markup=general_keyboard,
            parse_mode='html'
        )

    elif call.data == "developer_zone_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.developer_zone_cmd,
            reply_markup=developer_zone_keyboard,
            parse_mode='html'
        )

    elif call.data == "cybersecurity_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.cybersecurity_cmd,
            reply_markup=cyber_security_keyboard,
            parse_mode='html'
        )

    elif call.data == "ai_automation_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.ai_automation_cmd,
            reply_markup=ai_and_automation_keyboard,
            parse_mode='html'
        )

    elif call.data == "learning_resources_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.learning_resources_cmd,
            reply_markup=learning_resources_keyboard,
            parse_mode='html'
        )

    elif call.data == "developer_utility_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.developer_utility_cmd,
            reply_markup=dev_utilities_keyboard,
            parse_mode='html'
        )

    elif call.data == "community_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.community_cmd,
            reply_markup=community_keyboard,
            parse_mode='html',
            
        )

    elif call.data == "support_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.support_cmd,
            reply_markup=support_keyboard,
            parse_mode='html',
        )
        # ==========================================
    # 👨‍💻 SUPPORT CALLBACKS
    # ==========================================

    elif call.data == "developer_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.developer_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "contact_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.contact_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "feedback_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.feedback_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    # ==========================================
    # 🌐 COMMUNITY CALLBACKS
    # ==========================================

    elif call.data == "community_info_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.community_info_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "updates_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.updates_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "events_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.events_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    # ==========================================
    # 🛠️ DEVELOPER UTILITIES CALLBACKS
    # ==========================================

    elif call.data == "json_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.json_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "base64_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.base64_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "uuid_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.uuid_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "timestamp_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.timestamp_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    # ==========================================
    # 📚 LEARNING RESOURCES CALLBACKS
    # ==========================================

    elif call.data == "resources_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.resources_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "courses_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.courses_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "ebooks_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.ebooks_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "cheatsheets_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.cheatsheets_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    # ==========================================
    # 🤖 AI & AUTOMATION CALLBACKS
    # ==========================================

    elif call.data == "ai_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.ai_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "aitools_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.aitools_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "prompts_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.prompts_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "automation_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.automation_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    # ==========================================
    # 🛡️ CYBERSECURITY CALLBACKS
    # ==========================================

    elif call.data == "cyber_security_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.cybersecurity_info_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "ethicalHacking_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.ethicalhacking_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "security_tools_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.securitytools_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "ctf_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.ctf_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )
        # ==========================================
    # 💻 DEVELOPER ZONE CALLBACKS
    # ==========================================

    elif call.data == "language_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.language_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "roadmap_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.roadmap_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "snippets_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.snippets_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "project_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.project_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    # ==========================================
    # 🏠 GENERAL CALLBACKS
    # ==========================================

    elif call.data == "help_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.help_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )

    elif call.data == "about_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.about_cmd,
            parse_mode="HTML",
            reply_markup=back_keyboard
        )
    elif call.data == "home_callback":
        bot.answer_callback_query(call.id)
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            msg_library.wlcm_msg,
            parse_mode='html',
            message_effect_id='5104841245755180586',
            reply_markup=menu_keyboard
        )


# @bot.message_handler(func=lambda message:True)
# def process_button_commands(message):
#     if message.text == "/cybersecurity":
        

bot.infinity_polling()
