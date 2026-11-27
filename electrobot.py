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
print('date1',date1)
print('time1',time1)
print('date2',date2)
print('time2',time2)
#import re
#onov=soup.body.findAll(string='noop')
#print(onov)
for string in soup.stripped_strings:
 #   print(repr(string))
   if string.startswith("Онов"): 
        onov=string.split(": ", 1)[-1].strip()
        
print('onov',onov)
noti = False

def send_noti():
    print("Дані оновилися! Надсилаємо сповіщення...")
    # тут ваш код відправки повідомлення
import os

path = 'electrobot.csv'
  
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
print(rdate1, rtime1, rdate2, rtime2, ronov)
if (date1, time1, date2, time2) != (rdate1, rtime1, rdate2, rtime2):
    noti = True
if noti:
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([date1, time1, date2, time2, onov])
        send_noti()
if onov != ronov:
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([date1, time1, date2, time2, onov])
