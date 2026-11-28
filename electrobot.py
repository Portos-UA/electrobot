st_accept = "text/html" # говорим веб-серверу, 
                        # что хотим получить html
# имитируем подключение через браузер Mozilla на macOS
st_useragent = "Mozilla/5.0 (Macintosh; Intel Mac OS X 12_3_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.4 Safari/605.1.15"
# формируем хеш заголовков
headers = {
   "Accept": st_accept,
   "User-Agent": st_useragent
}
# импортируем модуль
import requests

# отправляем запрос с заголовками по нужному адресу
req = requests.get("https://www.roe.vsei.ua/disconnections", headers)
# считываем текст HTML-документа
src = req.text
# print(src)
from bs4 import BeautifulSoup

# инициализируем html-код страницы 
soup = BeautifulSoup(src, "lxml")
# считываем заголовок страницы
#title = soup.title.string
#print(title)
table = soup.find('table')
# then we can iterate through each row and extract either header or row values:
# header = []
#rows = []

for i, row in enumerate(table.find_all('tr')):
    if i == 4:
      for k, yac in enumerate(row.find_all('td')):
        if k == 0:
          date1=yac.text.strip()
        if k == 11:
          time1=yac.text.strip()
    if i == 5:
      for k, yac in enumerate(row.find_all('td')):
        if k == 0:
          date2=yac.text.strip()
        if k == 11:
          time2=yac.text.strip() 
# print(row.text.strip())
#        header = [el.text.strip() for el in row.find_all('th')]
#    if i == 4:
 #       rows.append([el.text.strip() for el in row.find_all('td')])



#print("mogmkomg")
# print('date1',date1)
# print('time1',time1)
# print('date2',date2)
# print('time2',time2)
#import re
#onov=soup.body.findAll(string='noop')
#print(onov)
for string in soup.stripped_strings:
 #   print(repr(string))
   if string.startswith("Онов"): 
        onov=string.split(": ", 1)[-1].strip()
        
# print('onov',onov)
noti = False

import json
import os
import requests
from config import BOT_TOKEN, VIBER_TOKEN, VIBER_ADMIN_ID
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

USERS_FILE = BASE_DIR / "users.json"
def send_viber_channel(date1, time1, date2, time2, onov):
    if not VIBER_TOKEN or not VIBER_ADMIN_ID:
        return

    url = "https://chatapi.viber.com/pa/post"
    headers = {
        "X-Viber-Auth-Token": VIBER_TOKEN
    }
    # Для Viber використовуємо чистий текст без HTML-тегів
    text = (
        f"⚡ Графік оновився!\n"
        f"Період 1: {date1} {time1}\n"
        f"Період 2: {date2} {time2}\n"
        f"Оновлено: {onov}"
    )
    payload = {
        "from": VIBER_ADMIN_ID,
        "type": "text",
        "text": text
    }

    try:
        res = requests.post(url, json=payload, headers=headers, timeout=10).json()
        if res.get("status") == 0:
            print("Viber: успішно опубліковано в канал")
        else:
            print(f"Помилка Viber: {res}")
    except requests.RequestException as e:
        print(f"Помилка з'єднання з Viber: {e}")


def load_users():
    if not os.path.exists(USERS_FILE):
        return []
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f)


def update_subscribers():
    """Перевіряє нових користувачів, які натиснули /start, і вітає їх."""
    users = load_users()
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    
    try:
        resp = requests.get(url, timeout=10).json()
    except requests.RequestException:
        return users

    if not resp.get("ok") or not resp.get("result"):
        return users

    last_update_id = 0
    for update in resp["result"]:
        last_update_id = update["update_id"]
        message = update.get("message", {})
        chat_id = message.get("chat", {}).get("id")
        text = message.get("text", "")

        if chat_id and chat_id not in users:
            users.append(chat_id)
            save_users(users)
            # Надсилаємо вітання новому підписнику
            requests.post(
                f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                json={"chat_id": chat_id, "text": "✅ Ви успішно підписалися на сповіщення!"},
                timeout=10
            )
        elif chat_id and text == "/stop":
            if chat_id in users:
                users.remove(chat_id)
                save_users(users)
                requests.post(
                    f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                    json={"chat_id": chat_id, "text": "❌ Ви відписалися від сповіщень."},
                    timeout=10
                )

    # Підтверджуємо Telegram, що обробили ці повідомлення, щоб не читати їх повторно
    if last_update_id:
        requests.get(url, params={"offset": last_update_id + 1}, timeout=10)

    return users


def send_noti(date1, time1, date2, time2, onov):
    # print('sendnoti start')
    users = update_subscribers()  # Оновлюємо список підписників перед розсилкою
    text = (
        f"⚡ <b>Графік оновився!</b>\n"
        f"Період 1: {date1} {time1}\n"
        f"Період 2: {date2} {time2}\n"
        f"<i>Оновлено: {onov}</i>"
    )
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    # print(url)

    for chat_id in users[:]:  # Ідемо по копії списку, щоб безпечно видаляти заблокованих
        try:
            res = requests.post(url, json={"chat_id": chat_id, "text": text, "parse_mode": "HTML"}, timeout=10)
            # print (res)
            # Якщо користувач заблокував бота (помилка 403), видаляємо його зі списку
            if res.status_code == 403:
                users.remove(chat_id)
                save_users(users)
        except requests.RequestException as e:
            print(f"Помилка з'єднання для {chat_id}: {e}")
    # 2. Публікація у канал Viber
    send_viber_channel(date1, time1, date2, time2, onov)

import os

path = BASE_DIR / 'electrobot.csv'
update_subscribers()  
# Check whether the specified 
# path exists or not 
if not os.path.exists(path):
#  print('none file')  
    with open(path, 'w') as fp:
       pass
 
import csv, sys
rdate1 = rtime1 = rdate2 = rtime2 = ronov = ''
with open(path, newline='') as f:
    reader = csv.reader(f)
    try:
        for row in reader:
            rdate1, rtime1, rdate2, rtime2, ronov = row
        #    print(row)
            pass
    except csv.Error as e:
        sys.exit('file {}, line {}: {}'.format(path, reader.line_num, e))
# print(rdate1, rtime1, rdate2, rtime2, ronov)
if (date1, time1, date2, time2) != (rdate1, rtime1, rdate2, rtime2):
    noti = True
if noti:
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([date1, time1, date2, time2, onov])
        send_noti(date1, time1, date2, time2, onov)
if onov != ronov:
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([date1, time1, date2, time2, onov])
