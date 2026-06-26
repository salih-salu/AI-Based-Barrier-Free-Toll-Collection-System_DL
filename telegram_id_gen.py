import requests

BOT_TOKEN = "8902404799:AAHASpcEJ2Fnp-dwhlBpAwZEEH610VMXCTA"

url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"

response = requests.get(url)

print(response.json())