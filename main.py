"""Navro'z to'ykhonasi boshqaruv paneli. Run: python main.py"""
from datetime import date, datetime, timedelta
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs
import calendar, hmac, os, secrets, threading, time
import booking

ADMIN_USER=os.environ.get('NAVROZ_ADMIN_USER','admin')
ADMIN_PASSWORD=os.environ.get('NAVROZ_ADMIN_PASSWORD')
SESSIONS={}

def money(n): return f"{n:,}".replace(',', ' ') + " so‘m"

def render(message='', month=None, user=None):
    today=date.today(); month=month or today.replace(day=1)
    panel_path='/admin' if not user or user['role']=='admin' else '/'
    prev=date(month.year-(month.month==1),(month.month-2)%12+1,1); nxt=date(month.year+(month.month==12),month.month%12+1,1)
    with booking.connect() as db:
        all_rows=db.execute("SELECT b.*,r.name room,m.name menu FROM bookings b JOIN rooms r ON r.id=b.room_id JOIN menus m ON m.id=b.menu_id ORDER BY event_date,id").fetchall()
        rows=all_rows if not user or user['role']=='admin' else [b for b in all_rows if b['user_id']==user['id']]
        rooms=db.execute('SELECT * FROM rooms WHERE active=1').fetchall(); menus=db.execute('SELECT * FROM menus WHERE active=1').fetchall()
    busy={(b['event_date'],b['room']):b for b in all_rows if b['status'] in ('reserved','completed')}
    cals=''
    for r in rooms:
        weeks=calendar.Calendar(0).monthdatescalendar(month.year,month.month)
        body=''.join('<tr>'+''.join(f"<td title='{d:%Y-%m-%d}{' · '+escape(busy[(d.isoformat(),r['name'])]['customer']) if (d.isoformat(),r['name']) in busy and (not user or user['role']=='admin') else ''}' class='{'muted' if d.month!=month.month else ''} {'busy' if (d.isoformat(),r['name']) in busy else 'free'}'><strong>{d.day}</strong><small>{('Bron' + (' · '+escape(busy[(d.isoformat(),r['name'])]['customer'][:12]) if not user or user['role']=='admin' else '')) if (d.isoformat(),r['name']) in busy else ('Bo‘sh' if d.month==month.month else '')}</small></td>" for d in w)+'</tr>' for w in weeks)
        cals+=f"<article class='card'><h3>{escape(r['name'])} <small>· {r['capacity']} kishilik</small></h3><table><tr>{''.join(f'<th>{x}</th>' for x in 'Du Se Cho Pa Ju Sha Ya'.split())}</tr>{body}</table></article>"
    status_labels={'reserved':'Kutilmoqda','completed':'Yakunlangan','cancelled':'Bekor qilingan'}
    bookings=''.join(f"<tr><td>{b['event_date']}</td><td>{escape(b['room'])}</td><td>{escape(b['customer'])}<small>{escape(b['phone'])}</small></td><td>{b['guests']}</td><td>{escape(b['menu'])}</td><td class=amount>{money(b['total_amount'])}</td><td class=amount>{money(b['deposit_required'])}</td><td><span class='status {b['status']}'>{status_labels[b['status']]}</span></td><td class=actions>{((('<form method=post action=/balance><input type=hidden name=id value='+str(b['id'])+'><button>Qoldiqni olish</button></form>') if not user or user['role']=='admin' else '')+'<form method=post action=/cancel><input type=hidden name=id value='+str(b['id'])+'><button class=cancel>Bekor qilish</button></form>') if b['status']=='reserved' else '—'}</td></tr>" for b in rows) or '<tr><td colspan=9>Hozircha bron yo‘q</td></tr>'
    optsr=''.join(f"<option value='{escape(r['name'])}'>{escape(r['name'])} · {r['capacity']} kishi</option>" for r in rooms)
    optsm=''.join(f"<option value='{escape(m['name'])}'>{escape(m['name'])} · {money(m['price_per_guest'])}/mehmon</option>" for m in menus)
    msg=f"<p class=notice>{escape(message)}</p>" if message else ''
    return f"""<!doctype html><html lang=uz><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>Navro‘z · Boshqaruv</title><style>
*{{box-sizing:border-box}}:root{{--green:#164c39;--green2:#247052;--gold:#d7b765;--ink:#192a22;--muted:#718078;--line:#e7ece7;--paper:#fff;--bg:#f4f6f2}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}}header{{background:linear-gradient(115deg,#113d2d,#1e6348);color:white;padding:19px max(22px,calc((100% - 1240px)/2));box-shadow:0 4px 18px #123d3020}}.head{{display:flex;align-items:center;justify-content:space-between;max-width:1240px;margin:auto}}.brand{{font:30px Georgia,serif;letter-spacing:.3px}}.brand span{{color:var(--gold)}}.head small{{color:#d9e7dd;font-size:13px;letter-spacing:.04em}}main{{max-width:1240px;margin:28px auto;padding:0 20px}}.intro{{display:flex;align-items:end;justify-content:space-between;margin:0 0 18px}}.eyebrow{{color:var(--green2);font-size:11px;font-weight:800;letter-spacing:.16em;text-transform:uppercase}}h1{{font-size:28px;letter-spacing:-.04em;margin:3px 0 0}}h2{{font-size:18px;margin:0}}h3{{font-size:15px;margin:0 0 14px}}.sub{{font-size:13px;color:var(--muted);margin:4px 0 0}}.card{{background:var(--paper);border:1px solid var(--line);border-radius:15px;padding:21px;box-shadow:0 4px 15px #20302808;margin-bottom:18px}}.calendar-card{{padding:22px 24px}}.months{{display:flex;justify-content:space-between;align-items:center;margin-bottom:17px}}.month-title{{font-size:19px;font-weight:750;letter-spacing:-.02em}}.month-nav{{display:flex;gap:8px}}.month-nav a{{display:inline-flex;align-items:center;gap:7px;text-decoration:none;border:1px solid var(--line);padding:8px 12px;border-radius:8px;color:#34483c;font-size:13px;font-weight:650;transition:.15s}}.month-nav a:hover{{border-color:#aac4b4;background:#f5faf6;color:var(--green)}}.cals{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}.cal{{border:1px solid var(--line);border-radius:11px;padding:15px 16px;background:#fff}}.cal-heading{{display:flex;align-items:center;justify-content:space-between;margin-bottom:12px}}.capacity{{font-size:11px;color:#68776e;background:#f1f4f1;padding:5px 8px;border-radius:20px}}table{{border-collapse:separate;border-spacing:3px;width:100%;font-size:12px}}th{{padding:6px 3px;color:#7b8981;font-size:10px;text-transform:uppercase;letter-spacing:.07em;font-weight:700}}.cal td{{height:44px;width:14.28%;padding:4px 2px;border:1px solid transparent;border-radius:8px;text-align:center;font-weight:650}}.cal td small{{display:block;font-size:9px;font-weight:550;margin-top:1px}}.busy{{background:#fff0ed!important;color:#a4483d;border-color:#f6ded9!important}}.free{{background:#edf6ef;color:#397354}}.muted{{opacity:.24}}.legend{{display:flex;gap:17px;color:#758078;font-size:12px;margin:13px 0 0}}.dot{{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:6px}}.green-dot{{background:#69a87b}}.red-dot{{background:#d98476}}.layout{{display:grid;grid-template-columns:320px minmax(0,1fr);gap:18px;align-items:start}}.form-card{{position:sticky;top:16px}}.section-head{{margin-bottom:16px}}label{{display:block;margin:13px 0 6px;font-size:12px;font-weight:700;color:#43554a}}input,select,textarea{{width:100%;padding:10px 11px;border:1px solid #dbe2dc;border-radius:8px;background:#fff;color:var(--ink);font:inherit;font-size:13px;outline:none;transition:border .15s,box-shadow .15s}}input:focus,select:focus,textarea:focus{{border-color:#6c9d7e;box-shadow:0 0 0 3px #24705216}}textarea{{min-height:70px;resize:vertical}}.hint{{font-size:11px;color:#819087;margin:5px 0 0}}button{{border:0;border-radius:8px;padding:9px 11px;background:var(--green2);color:white;font:inherit;font-size:12px;font-weight:700;cursor:pointer;transition:.15s}}button:hover{{background:#174b36;transform:translateY(-1px)}}.primary{{width:100%;margin-top:17px;padding:12px;font-size:13px;box-shadow:0 4px 10px #24705222}}.cancel{{background:#fff2ef;color:#a04438;border:1px solid #f1d9d4}}.cancel:hover{{background:#a04438;color:white}}.notice{{background:#fff7df;border:1px solid #f0e2b9;color:#765a1a;padding:13px 16px;border-radius:10px;margin:0 0 17px;font-size:14px}}.table-head{{display:flex;align-items:center;justify-content:space-between;margin-bottom:15px}}.count{{background:#edf5ef;color:#276447;border-radius:20px;padding:5px 9px;font-size:11px;font-weight:700}}.scroll{{overflow:auto}}.wide{{min-width:1050px;border-spacing:0}}.wide th{{text-align:left;padding:10px 9px;border-bottom:1px solid var(--line);color:#77847c}}.wide td{{text-align:left;padding:12px 9px;border-bottom:1px solid #eff2ef;vertical-align:middle;font-size:12px}}.wide tr:last-child td{{border-bottom:0}}.wide td small{{display:block;color:#859087;font-size:11px;margin-top:3px}}.status{{display:inline-block;border-radius:20px;padding:4px 8px;font-size:10px;font-weight:700;white-space:nowrap}}.reserved{{background:#fff4d9;color:#88671e}}.completed{{background:#e9f5eb;color:#34724e}}.cancelled{{background:#f1f2f1;color:#777}}.actions{{min-width:175px}}.actions form{{display:inline-block}}.amount{{white-space:nowrap;font-weight:650}}.footnote{{color:#849087;font-size:11px;margin:12px 0 0}}@media(max-width:900px){{.layout{{grid-template-columns:1fr}}.form-card{{position:static}}}}@media(max-width:650px){{header{{padding:15px 18px}}.brand{{font-size:25px}}.head small{{font-size:11px}}main{{margin:18px auto;padding:0 12px}}.intro{{align-items:start;flex-direction:column;gap:7px}}h1{{font-size:24px}}.card{{padding:16px;border-radius:12px}}.calendar-card{{padding:15px 11px}}.cals{{grid-template-columns:1fr}}.months{{align-items:center}}.month-title{{font-size:16px}}.month-nav a{{padding:7px 8px;font-size:11px}}.cal td{{height:39px}}}}
</style><body><header><div class=head><div class=brand>Navro‘<span>z</span></div><small>{'ADMIN' if not user or user['role']=='admin' else escape(user['username'].upper())} &nbsp; · &nbsp; <a style='color:#e2d19a' href=/logout>Chiqish</a></small></div></header><main>{msg}<div class=intro><div><div class=eyebrow>Navro‘z to‘yxonasi</div><h1>{'Bronlar boshqaruvi' if not user or user['role']=='admin' else 'Mening bronlarim'}</h1><p class=sub>{'Zallar bandligini kuzating va buyurtmalarni boshqaring.' if not user or user['role']=='admin' else 'Zal bandligini tekshirib, buyurtmalaringizni boshqaring.'}</p></div></div>
<section class='card calendar-card'><div class=months><div class=month-title>{month.strftime('%B %Y')}</div><div class=month-nav><a href='{panel_path}?month={prev:%Y-%m}'>← <span>Oldingi</span></a><a href='{panel_path}?month={nxt:%Y-%m}'><span>Keyingi</span> →</a></div></div><div class=cals>{cals}</div><div class=legend><span><i class='dot green-dot'></i>Bo‘sh</span><span><i class='dot red-dot'></i>Band</span></div></section>
<div class=layout><section class='card form-card'><div class=section-head><div class=eyebrow>Yangi buyurtma</div><h2>Zalni bron qilish</h2><p class=sub>Zaklad avtomatik 50% hisoblanadi.</p></div><form method=post action=/book>{"<label>Mijoz ismi</label><input name=customer required maxlength=80 placeholder='Ism Familiya'>" if not user or user['role']=='admin' else ''}<label>Telefon raqami</label><input name=phone required maxlength=25 placeholder='+998 90 123 45 67'><label>Tadbir sanasi</label><input type=date name=event_date min='{today+timedelta(days=30)}' required><p class=hint>Kamida 30 kun oldindan bron qilinadi.</p><label>Zal</label><select name=room>{optsr}</select><label>Mehmonlar soni</label><input type=number name=guests min=1 max=500 required placeholder='Masalan, 150'><label>Menyu</label><select name=menu>{optsm}</select><label>Izoh</label><textarea name=note maxlength=500 placeholder='Qo‘shimcha talablar...'></textarea><button class=primary>Bronni saqlash · 50% zaklad</button></form></section>
<section class=card><div class=table-head><div><h2>Bronlar va to‘lovlar</h2><p class=sub>Zaklad, qoldiq va bron holati</p></div><span class=count>{len(rows)} ta buyurtma</span></div><div class=scroll><table class='wide'><tr><th>Sana</th><th>Zal</th><th>Mijoz</th><th>Mehmon</th><th>Menyu</th><th>Jami</th><th>Zaklad</th><th>Holat</th><th>Amallar</th></tr>{bookings}</table></div><p class=footnote>Zaklad bekor qilinganda to‘liq qaytarim sifatida qayd etiladi.</p></section></div></main></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def send_page(self,text):
        data=text.encode(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_GET(self):
        booking.expire_bookings()
        if self.path=='/logout':
            token=self.cookies().get('navroz_session'); SESSIONS.pop(token,None)
            self.send_response(303); self.send_header('Location','/login'); self.send_header('Set-Cookie','navroz_session=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0'); self.end_headers(); return
        if self.path=='/register': return self.send_page(self.register_page())
        if self.path=='/login' or self.path=='/admin/login': return self.send_page(self.login_page(admin=self.path.startswith('/admin')))
        user=self.current_user()
        if not user: return self.login_redirect()
        if self.path.startswith('/admin') and user['role']!='admin': return self.login_redirect('/login')
        if self.path=='/' and user['role']=='admin': return self.login_redirect('/admin')
        month=None
        try:
            value=parse_qs(self.path.partition('?')[2]).get('month',[''])[0]
            if value: month=datetime.strptime(value,'%Y-%m').date().replace(day=1)
        except ValueError: pass
        self.send_page(render(month=month,user=user))
    def do_POST(self):
        booking.expire_bookings()
        data=parse_qs(self.rfile.read(int(self.headers.get('Content-Length',0))).decode()); v=lambda k:data.get(k,[''])[0].strip()
        if self.path=='/register':
            try:
                booking.create_user(v('username'),v('password'))
                return self.send_page(self.login_page('Hisob yaratildi. Endi tizimga kiring.'))
            except (ValueError,Exception) as e:
                text='Bu login band.' if 'UNIQUE' in str(e) else str(e)
                return self.send_page(self.register_page(text))
        if self.path=='/login' or self.path=='/admin/login':
            account=booking.get_user(v('username'))
            if account and booking.verify_password(v('password'),account['password_hash']) and (not self.path.startswith('/admin') or account['role']=='admin'):
                token=secrets.token_urlsafe(32); SESSIONS[token]=account['id']
                target='/admin' if account['role']=='admin' else '/'
                self.send_response(303); self.send_header('Location',target); self.send_header('Set-Cookie',f'navroz_session={token}; Path=/; HttpOnly; SameSite=Strict'); self.end_headers(); return
            return self.send_page(self.login_page('Login yoki parol noto‘g‘ri.',self.path.startswith('/admin')))
        user=self.current_user()
        if not user: return self.login_redirect()
        if self.path in ('/book','/cancel') and user['role']!='admin':
            with booking.connect() as db: account=db.execute('SELECT username FROM users WHERE id=?',(user['id'],)).fetchone()
            form_username=account['username']
        elif self.path in ('/book','/cancel') and user['role']=='admin': form_username=None
        elif self.path=='/balance' and user['role']=='admin': pass
        else: return self.login_redirect('/login')
        try:
            if self.path=='/book':
                customer=v('customer') if user['role']=='admin' else form_username
                bid=booking.book(customer,v('phone'),v('event_date'),v('room'),v('menu'),int(v('guests')),v('note'),user_id=None if user['role']=='admin' else user['id'])
                with booking.connect() as db: b=db.execute('SELECT * FROM bookings WHERE id=?',(bid,)).fetchone()
                message=f"Bron #{bid} saqlandi. Zaklad: {money(b['deposit_required'])}."
            elif self.path=='/balance': message=f"Qoldiq to‘lovi olindi: {money(booking.record_balance(int(v('id'))))}. Bron yakunlandi."
            elif self.path=='/cancel':
                bid=int(v('id'))
                if user['role']!='admin':
                    with booking.connect() as db:
                        if not db.execute('SELECT 1 FROM bookings WHERE id=? AND user_id=?',(bid,user['id'])).fetchone(): raise ValueError('Bu bron sizga tegishli emas')
                message=f"Bron bekor qilindi. Zaklad qaytarimi: {money(booking.cancel_booking(bid))}."
            else: message='So‘rov topilmadi.'
        except (ValueError,TypeError) as e: message=str(e) or 'Ma’lumotlarni tekshiring.'
        except Exception as e:
            message='Bu sana va zal band.' if 'UNIQUE' in str(e) else f'Amal bajarilmadi: {e}'
        self.send_page(render(message,user=user))
    def cookies(self):
        values={}
        for item in self.headers.get('Cookie','').split(';'):
            if '=' in item:
                key,value=item.strip().split('=',1); values[key]=value
        return values
    def current_user(self):
        uid=SESSIONS.get(self.cookies().get('navroz_session'))
        if not uid: return None
        with booking.connect() as db: return db.execute('SELECT id,username,role FROM users WHERE id=?',(uid,)).fetchone()
    def login_redirect(self,path='/login'):
        self.send_response(303); self.send_header('Location',path); self.end_headers()
    def login_page(self,message='',admin=False):
        notice=f"<div class=error>{escape(message)}</div>" if message else ''
        return f"""<!doctype html><html lang=uz><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>Admin kirish · Navro‘z</title>
<style>*{{box-sizing:border-box}}body{{margin:0;min-height:100vh;display:grid;place-items:center;background:radial-gradient(ellipse at 50% 0%,#e3eee5,#f4f6f2 62%);font:15px system-ui,-apple-system,'Segoe UI',sans-serif;color:#192a22}}.box{{width:min(420px,calc(100% - 32px));background:#fff;border:1px solid #e4ebe4;border-radius:18px;padding:34px;box-shadow:0 18px 50px #173e2c18}}.brand{{font:30px Georgia,serif;color:#164c39;text-align:center}}.brand span{{color:#c8a64e}}h1{{font-size:21px;text-align:center;margin:22px 0 5px}}.sub{{text-align:center;color:#77847c;font-size:13px;margin:0 0 22px}}label{{display:block;font-size:12px;font-weight:700;margin:14px 0 6px}}input{{width:100%;padding:12px;border:1px solid #dbe2dc;border-radius:8px;font:inherit;outline:none}}input:focus{{border-color:#6c9d7e;box-shadow:0 0 0 3px #24705216}}button{{width:100%;margin-top:20px;border:0;border-radius:8px;padding:12px;background:#1e6348;color:white;font-weight:700;font-size:14px;cursor:pointer}}button:hover{{background:#164c39}}.error{{background:#fff0ed;color:#a04438;border-radius:8px;padding:10px;font-size:13px}}.link{{display:block;text-align:center;color:#246448;margin-top:16px;font-size:13px}}</style>
<body><main class=box><div class=brand>Navro‘<span>z</span></div><h1>{'Admin paneliga kirish' if admin else 'Hisobingizga kiring'}</h1><p class=sub>Bron va to‘lovlarni boshqarish uchun tizimga kiring.</p>{notice}<form method=post action={'/admin/login' if admin else '/login'}><label>Login</label><input name=username autocomplete=username required autofocus><label>Parol</label><input type=password name=password autocomplete=current-password required><button>Kirish</button></form><a class=link href='/register'>Yangi foydalanuvchi? Ro‘yxatdan o‘tish</a></main></body></html>"""
    def register_page(self,message=''):
        notice=f"<div class=error>{escape(message)}</div>" if message else ''
        return f"""<!doctype html><html lang=uz><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>Ro‘yxatdan o‘tish · Navro‘z</title><style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#f4f6f2;font:15px system-ui;color:#192a22}}.box{{width:min(420px,calc(100% - 32px));background:white;border:1px solid #e4ebe4;border-radius:18px;padding:34px;box-shadow:0 18px 50px #173e2c18}}h1{{font:22px Georgia;color:#164c39}}label{{display:block;font-size:12px;font-weight:bold;margin:14px 0 6px}}input{{width:100%;padding:12px;border:1px solid #dbe2dc;border-radius:8px}}button{{width:100%;margin-top:20px;padding:12px;background:#1e6348;color:white;border:0;border-radius:8px;font-weight:bold}}a{{display:block;text-align:center;margin-top:16px;color:#246448}}.error{{color:#a04438;background:#fff0ed;padding:10px;border-radius:8px}}</style><main class=box><h1>Foydalanuvchi hisobi</h1><p>Bron qilish uchun hisob yarating.</p>{notice}<form method=post action=/register><label>Login</label><input name=username required minlength=3 maxlength=50><label>Parol (kamida 8 belgi)</label><input type=password name=password required minlength=8><button>Ro‘yxatdan o‘tish</button></form><a href=/login>Kirish sahifasiga qaytish</a></main></html>"""
    def log_message(self,fmt,*args): print(fmt%args)

if __name__=='__main__':
    booking.migrate()
    admin=booking.get_user(ADMIN_USER)
    if not admin:
        if not ADMIN_PASSWORD:
            ADMIN_PASSWORD=secrets.token_urlsafe(15)
            print(f"Birinchi admin login: {ADMIN_USER}\nAdmin parol (saqlab qo‘ying): {ADMIN_PASSWORD}")
        booking.create_user(ADMIN_USER,ADMIN_PASSWORD,'admin')
    elif admin['role']!='admin':
        raise RuntimeError('NAVROZ_ADMIN_USER mijoz loginiga to‘g‘ri kelib qoldi; boshqa admin login belgilang')
    booking.expire_bookings()
    def expiry_worker():
        while True:
            time.sleep(60)
            try: booking.expire_bookings()
            except Exception as error: print(f'Avtomatik bron tekshiruvi xatosi: {error}')
    threading.Thread(target=expiry_worker,daemon=True).start()
    print('Navro‘z tizimi: http://127.0.0.1:8000/login'); ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
