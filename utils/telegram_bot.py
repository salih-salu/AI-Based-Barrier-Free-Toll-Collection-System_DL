import requests

BOT_TOKEN = "8902404799:AAHASpcEJ2Fnp-dwhlBpAwZEEH610VMXCTA"

def send_message(chat_id, message):

    url = (
        f"https://api.telegram.org/bot"
        f"{BOT_TOKEN}/sendMessage"
    )

    data = {
        "chat_id": chat_id,
        "text": message
    }

    requests.post(url, data=data)