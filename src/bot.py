"""Yacht booking Telegram bot prototype.

No token in code/chat. Token later only via protected form / env on server.
Demo tours/skippers are fictional and marked DEMO.
Pure stdlib logic so prototype runs anywhere; Telegram layer is thin HTTP.
"""
import calendar, json, os, sqlite3, urllib.request
from dataclasses import dataclass
from datetime import date, timedelta

@dataclass
class Tour:
    id:str; title:str; route:str; start:date; end:date; program:str; price_eur:int; places:int
@dataclass
class Skipper:
    id:str; name:str; bio:str; photo:str  # photo path/url, shown as round avatar in Telegram profile/buttons caption

# DEMO fictional data — replace with real tours/photos before launch
TOURS=[
 Tour("demo-med-sep","DEMO Средиземное море","Мармарис → Фетхие → Гёчек",date(2027,9,15),date(2027,9,20),"Бухты, купание, закат у острова, ужин на борту",890,8),
 Tour("demo-aegean-oct","DEMO Эгейские острова","Бодрум → Кос → Калимнос",date(2027,10,20),date(2027,10,30),"Острова, старые порты, снорклинг, таверны",1290,6),
 Tour("demo-weekend","DEMO Выходные под парусом","Марина → ближайшие бухты",date(2027,8,7),date(2027,8,8),"Короткий выход, обучение основам, закат",190,10),
]
SKIPPERS=[
 Skipper("anzhi","Шкипер Анжи","DEMO: спокойный капитан, любит закаты и бухты.","assets/skipper-anzhi.jpg"),
 Skipper("john","Шкипер Джон","DEMO: опытный мореход, обучение новичков.","assets/skipper-john.jpg"),
]

def free_dates(tour, booked:set[date]):
    d=tour.start; out=[]
    while d<=tour.end:
        if d not in booked: out.append(d)
        d+=timedelta(days=1)
    return out

def calendar_keyboard(year,month,free:set[date]):
    """Telegram inline keyboard rows; free days clickable, others blank."""
    rows=[[ {"text":f"{calendar.month_name[month]} {year}","callback_data":"noop"} ]]
    rows.append([{"text":d,"callback_data":"noop"} for d in ["Пн","Вт","Ср","Чт","Пт","Сб","Вс"]])
    for week in calendar.monthcalendar(year,month):
        row=[]
        for day in week:
            if day==0: row.append({"text":" ","callback_data":"noop"})
            else:
                dt=date(year,month,day)
                row.append({"text":f"✅{day}" if dt in free else str(day),
                            "callback_data":f"date:{dt.isoformat()}" if dt in free else "busy"})
        rows.append(row)
    return {"inline_keyboard":rows}

def tour_card(t): return f"⛵ <b>{t.title}</b>\n📍 {t.route}\n📅 {t.start:%d.%m.%Y} — {t.end:%d.%m.%Y}\n🗺 {t.program}\n💶 от {t.price_eur} € · мест: {t.places}"
def skipper_card(s): return f"🧭 <b>{s.name}</b>\n{s.bio}\n<i>Фото шкипера отправляется отдельным сообщением, в Telegram оно круглое в профиле/превью.</i>"
def confirmation(t,s,day,name): return f"✅ <b>Вы записаны!</b>\n{name}, тур: {t.title}\n📍 {t.route}\n📅 Дата выезда: {day:%d.%m.%Y}\n🧭 {s.name}\nМы напишем детали встречи в марине. Хорошего ветра! ⛵"

class Store:
    def __init__(self,path="yacht.db"):
        self.db=sqlite3.connect(path); self.db.execute("CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY,tour TEXT,skipper TEXT,day TEXT,name TEXT,chat_id TEXT,status TEXT)")
    def book(self,tour,skipper,day,name,chat_id):
        cur=self.db.execute("INSERT INTO bookings(tour,skipper,day,name,chat_id,status) VALUES(?,?,?,?,?,'pending')",(tour,skipper,day.isoformat(),name,str(chat_id))); self.db.commit(); return cur.lastrowid
    def decide(self,bid,ok):
        self.db.execute("UPDATE bookings SET status=? WHERE id=?",("confirmed" if ok else "rejected",bid)); self.db.commit()
    def booked_dates(self,tour):
        return {date.fromisoformat(r[0]) for r in self.db.execute("SELECT day FROM bookings WHERE tour=? AND status='confirmed'",(tour,))}

# Flow: /start -> tours -> tour card -> skippers (photo) -> calendar free dates -> name/phone -> pending -> admin approve/reject -> client confirmation
# Admin: ADMIN_CHAT_ID env, buttons approve:<id> / reject:<id>, list pending.
def send(token,chat_id,text,keyboard=None,photo=None):
    method="sendPhoto" if photo else "sendMessage"
    payload={"chat_id":chat_id,"parse_mode":"HTML",**({"photo":photo,"caption":text} if photo else {"text":text})}
    if keyboard: payload["reply_markup"]=keyboard
    req=urllib.request.Request(f"https://api.telegram.org/bot{token}/{method}",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(req,timeout=20))

if __name__=="__main__":
    print("DEMO tours/skippers (fictional):")
    for t in TOURS: print(tour_card(t),"\n")
    for s in SKIPPERS: print(skipper_card(s))
    print(confirmation(TOURS[0],SKIPPERS[0],TOURS[0].start,"Гость"))
    print("Token not required for demo. For launch set TELEGRAM_BOT_TOKEN via protected form/server env, never in chat.")
