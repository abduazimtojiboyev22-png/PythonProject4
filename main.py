"""Navro'z to'ykhonasi boshqaruv paneli. Run: python main.py"""
from datetime import date, datetime, timedelta
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs
import calendar
import booking

def money(n): return f"{n:,}".replace(',', ' ') + " so‘m"

def render(message='', month=None):
    today=date.today(); month=month or today.replace(day=1)
    prev=date(month.year-(month.month==1),(month.month-2)%12+1,1); nxt=date(month.year+(month.month==12),month.month%12+1,1)
    with booking.connect() as db:
        rows=db.execute("SELECT b.*,r.name room,m.name menu FROM bookings b JOIN rooms r ON r.id=b.room_id JOIN menus m ON m.id=b.menu_id ORDER BY event_date,id").fetchall()
        rooms=db.execute('SELECT * FROM rooms WHERE active=1').fetchall(); menus=db.execute('SELECT * FROM menus WHERE active=1').fetchall()
    busy={(b['event_date'],b['room']) for b in rows if b['status'] in ('reserved','completed')}
    cals=''
    for r in rooms:
        weeks=calendar.Calendar(0).monthdatescalendar(month.year,month.month)
        body=''.join('<tr>'+''.join(f"<td class='{'muted' if d.month!=month.month else ''} {'busy' if (d.isoformat(),r['name']) in busy else 'free'}'>{d.day}<small>{'Band' if (d.isoformat(),r['name']) in busy else ('Bo‘sh' if d.month==month.month else '')}</small></td>" for d in w)+'</tr>' for w in weeks)
        cals+=f"<article class='card'><h3>{escape(r['name'])} <small>· {r['capacity']} kishilik</small></h3><table><tr>{''.join(f'<th>{x}</th>' for x in 'Du Se Cho Pa Ju Sha Ya'.split())}</tr>{body}</table></article>"
    bookings=''.join(f"<tr><td>{b['event_date']}</td><td>{escape(b['room'])}</td><td>{escape(b['customer'])}<small>{escape(b['phone'])}</small></td><td>{b['guests']}</td><td>{escape(b['menu'])}</td><td>{money(b['total_amount'])}</td><td>{money(b['deposit_required'])}</td><td>{escape(b['status'])}</td><td>{'<form method=post action=/balance><input type=hidden name=id value='+str(b['id'])+'><button>Qoldiqni olish</button></form><form method=post action=/cancel><input type=hidden name=id value='+str(b['id'])+'><button class=cancel>Bekor qilish / zakladni qaytarish</button></form>' if b['status']=='reserved' else '—'}</td></tr>" for b in rows) or '<tr><td colspan=9>Hozircha bron yo‘q</td></tr>'
    optsr=''.join(f"<option value='{escape(r['name'])}'>{escape(r['name'])} · {r['capacity']} kishi</option>" for r in rooms)
    optsm=''.join(f"<option value='{escape(m['name'])}'>{escape(m['name'])} · {money(m['price_per_guest'])}/mehmon</option>" for m in menus)
    msg=f"<p class=notice>{escape(message)}</p>" if message else ''
    return f"""<!doctype html><html lang=uz><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>Navro‘z · Boshqaruv</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f3f5f2;color:#203028;font:15px Arial}}header{{padding:22px max(20px,calc((100% - 1180px)/2));background:#123d30;color:white;font:28px Georgia}}header small{{float:right;font:14px Arial;margin-top:8px}}main{{max-width:1180px;margin:25px auto;padding:0 18px}}.card{{background:white;border:1px solid #e1e7e1;border-radius:12px;padding:18px;margin-bottom:18px}}h2{{margin-top:0}}h3{{margin-top:0}}h3 small,td small{{color:#65736a;font:12px Arial}}table{{border-collapse:collapse;width:100%;font-size:13px}}td,th{{padding:8px;border:1px solid #edf0ed;text-align:center}}td small{{display:block;margin-top:4px}}.busy{{background:#f8deda;color:#913d32}}.free{{background:#e8f4eb;color:#286346}}.muted{{opacity:.35}}.cals{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}.months{{display:flex;justify-content:space-between;align-items:center}}a{{color:#176047;font-weight:bold}}.layout{{display:grid;grid-template-columns:330px 1fr;gap:18px}}label{{display:block;margin:12px 0 5px;font-weight:bold;font-size:13px}}input,select,textarea{{width:100%;padding:10px;border:1px solid #d5ddd5;border-radius:6px;font:inherit}}button{{border:0;border-radius:6px;padding:9px;background:#1c6249;color:white;cursor:pointer;margin:3px 0}}.cancel{{background:#a94c3f}}.notice{{background:#fff1cc;padding:12px;border-radius:7px}}.scroll{{overflow:auto}}.wide{{min-width:1050px}}.wide td,.wide th{{text-align:left}}.mutedrow{{color:#888}}@media(max-width:850px){{.layout,.cals{{grid-template-columns:1fr}}header{{padding:18px}}header small{{float:none;display:block}}}}</style><body><header>Navro‘z <small>Admin · Bron va to‘lovlar</small></header><main>{msg}
<section class=card><div class=months><a href='/?month={prev:%Y-%m}'>← Oldingi oy</a><h2>{month:%Y-%m}</h2><a href='/?month={nxt:%Y-%m}'>Keyingi oy →</a></div><div class=cals>{cals}</div><p>🟩 Bo‘sh · 🟥 Band</p></section>
<div class=layout><section class=card><h2>Bron kiritish</h2><form method=post action=/book><label>Mijoz</label><input name=customer required maxlength=80><label>Telefon</label><input name=phone required maxlength=25><label>Sana · kamida 30 kun oldin</label><input type=date name=event_date min='{today+timedelta(days=30)}' required><label>Zal</label><select name=room>{optsr}</select><label>Mehmonlar</label><input type=number name=guests min=1 max=500 required><label>Menyu</label><select name=menu>{optsm}</select><label>Izoh</label><textarea name=note></textarea><button>Bron + 50% zaklad</button></form></section>
<section class=card><h2>Boshqaruv · bronlar va to‘lovlar</h2><div class=scroll><table class='wide'><tr><th>Sana</th><th>Zal</th><th>Mijoz</th><th>Mehmon</th><th>Menyu</th><th>Jami</th><th>Zaklad</th><th>Holat</th><th>Amallar</th></tr>{bookings}</table></div></section></div></main></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def send_page(self,text):
        data=text.encode(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_GET(self):
        month=None
        try:
            value=parse_qs(self.path.partition('?')[2]).get('month',[''])[0]
            if value: month=datetime.strptime(value,'%Y-%m').date().replace(day=1)
        except ValueError: pass
        self.send_page(render(month=month))
    def do_POST(self):
        data=parse_qs(self.rfile.read(int(self.headers.get('Content-Length',0))).decode()); v=lambda k:data.get(k,[''])[0].strip()
        try:
            if self.path=='/book':
                bid=booking.book(v('customer'),v('phone'),v('event_date'),v('room'),v('menu'),int(v('guests')),v('note'))
                with booking.connect() as db: b=db.execute('SELECT * FROM bookings WHERE id=?',(bid,)).fetchone()
                message=f"Bron #{bid} saqlandi. Zaklad: {money(b['deposit_required'])}."
            elif self.path=='/balance': message=f"Qoldiq to‘lovi olindi: {money(booking.record_balance(int(v('id'))))}. Bron yakunlandi."
            elif self.path=='/cancel': message=f"Bron bekor qilindi. Zaklad qaytarimi: {money(booking.cancel_booking(int(v('id'))))}."
            else: message='So‘rov topilmadi.'
        except (ValueError,TypeError) as e: message=str(e) or 'Ma’lumotlarni tekshiring.'
        except Exception as e:
            message='Bu sana va zal band.' if 'UNIQUE' in str(e) else f'Amal bajarilmadi: {e}'
        self.send_page(render(message))
    def log_message(self,fmt,*args): print(fmt%args)

if __name__=='__main__':
    booking.migrate(); print('Navro‘z boshqaruv paneli: http://127.0.0.1:8000'); ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
