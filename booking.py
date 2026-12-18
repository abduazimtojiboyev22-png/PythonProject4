"""Navro'z bron tizimining ma'lumotlar qatlami va biznes amallari."""
import sqlite3
from datetime import date

ROOMS = {"Katta zal": 500, "Kichik zal": 150}
MENUS = {"Standart": 150_000, "Premium": 250_000, "Maxsus": 350_000}
DB_PATH = "navroz.db"

MIGRATIONS = [
    (1, """CREATE TABLE rooms(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, capacity INTEGER NOT NULL CHECK(capacity>0), active INTEGER NOT NULL DEFAULT 1);
    CREATE TABLE menus(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, price_per_guest INTEGER NOT NULL CHECK(price_per_guest>=0), active INTEGER NOT NULL DEFAULT 1);
    CREATE TABLE bookings(id INTEGER PRIMARY KEY, customer TEXT NOT NULL, phone TEXT NOT NULL, event_date TEXT NOT NULL, room_id INTEGER NOT NULL REFERENCES rooms(id), menu_id INTEGER NOT NULL REFERENCES menus(id), guests INTEGER NOT NULL CHECK(guests>0), total_amount INTEGER NOT NULL, deposit_required INTEGER NOT NULL, status TEXT NOT NULL CHECK(status IN ('reserved','completed','cancelled')), note TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
    CREATE UNIQUE INDEX one_active_booking_per_room_day ON bookings(event_date, room_id) WHERE status IN ('reserved','completed');
    CREATE TABLE payments(id INTEGER PRIMARY KEY, booking_id INTEGER NOT NULL REFERENCES bookings(id), kind TEXT NOT NULL CHECK(kind IN ('deposit','balance','refund')), amount INTEGER NOT NULL CHECK(amount>0), paid_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, note TEXT NOT NULL DEFAULT '');"""),
    (2, "CREATE INDEX bookings_by_date ON bookings(event_date); CREATE INDEX payments_by_booking ON payments(booking_id);"),
    (3, "CREATE TABLE users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('admin','customer')), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP); ALTER TABLE bookings ADD COLUMN user_id INTEGER REFERENCES users(id);")
]

def connect(path=None):
    path=path or DB_PATH
    db=sqlite3.connect(path); db.row_factory=sqlite3.Row; db.execute('PRAGMA foreign_keys=ON'); return db

def password_hash(password, salt=None):
    import hashlib, secrets
    salt=salt or secrets.token_hex(16)
    digest=hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),240_000).hex()
    return f'{salt}${digest}'

def verify_password(password, encoded):
    import hmac
    salt,digest=encoded.split('$',1)
    return hmac.compare_digest(password_hash(password,salt).split('$',1)[1],digest)

def create_user(username,password,role='customer',path=None):
    path=path or DB_PATH
    if len(username.strip())<3 or len(password)<8 or role not in ('admin','customer'):
        raise ValueError('Login kamida 3, parol kamida 8 belgidan iborat bo‘lsin')
    with connect(path) as db:
        cur=db.execute('INSERT INTO users(username,password_hash,role) VALUES(?,?,?)',(username.strip(),password_hash(password),role))
        return cur.lastrowid

def get_user(username,path=None):
    path=path or DB_PATH
    with connect(path) as db: return db.execute('SELECT * FROM users WHERE username=?',(username,)).fetchone()

def migrate(path=None):
    path=path or DB_PATH
    with connect(path) as db:
        legacy = False
        exists = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='bookings'").fetchone()
        if exists and 'room_id' not in {r['name'] for r in db.execute('PRAGMA table_info(bookings)')}:
            db.execute('ALTER TABLE bookings RENAME TO legacy_bookings')
            legacy = True
        db.execute('CREATE TABLE IF NOT EXISTS schema_migrations(version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)')
        applied={r[0] for r in db.execute('SELECT version FROM schema_migrations')}
        for version, sql in MIGRATIONS:
            if version not in applied:
                db.executescript(sql)
                db.execute('INSERT INTO schema_migrations(version) VALUES(?)',(version,))
        db.executemany('INSERT OR IGNORE INTO rooms(name,capacity) VALUES(?,?)',ROOMS.items())
        db.executemany('INSERT OR IGNORE INTO menus(name,price_per_guest) VALUES(?,?)',MENUS.items())
        if legacy:
            room_id=db.execute("SELECT id FROM rooms WHERE name='Katta zal'").fetchone()[0]
            menu_id=db.execute("SELECT id FROM menus WHERE name='Standart'").fetchone()[0]
            for old in db.execute('SELECT * FROM legacy_bookings').fetchall():
                total=old['guests']*MENUS['Standart']; deposit=(total+1)//2
                cur=db.execute("INSERT INTO bookings(customer,phone,event_date,room_id,menu_id,guests,total_amount,deposit_required,status,note) VALUES(?,?,?,?,?,?,?,?, 'reserved',?)",(old['customer'],old['phone'],old['event_date'],room_id,menu_id,old['guests'],total,deposit,old['note'] or ''))
                db.execute("INSERT INTO payments(booking_id,kind,amount,note) VALUES(?,'deposit',?,'Zaklad migratsiyasi')",(cur.lastrowid,deposit))
            db.execute('DROP TABLE legacy_bookings')

def book(customer,phone,event_date,room,menu,guests,note='',path=None, today=None,user_id=None):
    """Bron yaratib, 50% zaklad to'lovini ham yozadi; transaction atomik."""
    path=path or DB_PATH
    today=today or date.today()
    from datetime import datetime, timedelta
    day=datetime.strptime(event_date,'%Y-%m-%d').date()
    if day < today+timedelta(days=30): raise ValueError('Bron kamida 30 kun oldin olinadi')
    with connect(path) as db:
        r=db.execute('SELECT * FROM rooms WHERE name=? AND active=1',(room,)).fetchone()
        m=db.execute('SELECT * FROM menus WHERE name=? AND active=1',(menu,)).fetchone()
        if not customer.strip() or not phone.strip() or not r or not m: raise ValueError('Mijoz, telefon, zal yoki menyu noto‘g‘ri')
        if not 1<=int(guests)<=r['capacity']: raise ValueError(f"Mehmonlar soni {r['capacity']} sig‘imdan oshmasin")
        total=int(guests)*m['price_per_guest']; deposit=(total+1)//2
        try:
            cur=db.execute("INSERT INTO bookings(customer,phone,event_date,room_id,menu_id,guests,total_amount,deposit_required,status,note,user_id) VALUES(?,?,?,?,?,?,?,?, 'reserved',?,?)",(customer.strip(),phone.strip(),event_date,r['id'],m['id'],guests,total,deposit,note,user_id))
        except sqlite3.IntegrityError as exc:
            raise ValueError('Bu sana va zal band') from exc
        bid=cur.lastrowid
        db.execute("INSERT INTO payments(booking_id,kind,amount,note) VALUES(?,'deposit',?,'Bron paytidagi 50% zaklad')",(bid,deposit))
        return bid

def record_balance(booking_id,path=None):
    path=path or DB_PATH
    with connect(path) as db:
        b=db.execute('SELECT * FROM bookings WHERE id=?',(booking_id,)).fetchone()
        if not b or b['status']!='reserved': raise ValueError('Faqat faol bron uchun qoldiq to‘lov olinadi')
        paid=db.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE booking_id=? AND kind IN ('deposit','balance')",(booking_id,)).fetchone()[0]
        due=b['total_amount']-paid
        if due<=0: raise ValueError('To‘lov to‘liq qilingan')
        db.execute("INSERT INTO payments(booking_id,kind,amount,note) VALUES(?,'balance',?,'To‘ydan keyingi qoldiq to‘lovi')",(booking_id,due))
        db.execute("UPDATE bookings SET status='completed' WHERE id=?",(booking_id,))
        return due

def cancel_booking(booking_id,path=None):
    path=path or DB_PATH
    with connect(path) as db:
        b=db.execute("SELECT * FROM bookings WHERE id=? AND status='reserved'",(booking_id,)).fetchone()
        if not b: raise ValueError('Faqat faol bron bekor qilinadi')
        paid=db.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE booking_id=? AND kind IN ('deposit','balance')",(booking_id,)).fetchone()[0]
        db.execute("UPDATE bookings SET status='cancelled' WHERE id=?",(booking_id,))
        if paid: db.execute("INSERT INTO payments(booking_id,kind,amount,note) VALUES(?,'refund',?,'Bekor qilingandagi to‘liq qaytarim')",(booking_id,paid))
        return paid

def expire_bookings(path=None,today=None):
    """O'tgan tadbir kunidagi faol bronlarni bekor qilib, to'lovni qaytarimda qayd etadi."""
    path=path or DB_PATH
    today=today or date.today()
    with connect(path) as db:
        expired=db.execute("SELECT id FROM bookings WHERE status='reserved' AND event_date<?",(today.isoformat(),)).fetchall()
        refunded=0
        for item in expired:
            bid=item['id']
            paid=db.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE booking_id=? AND kind IN ('deposit','balance')",(bid,)).fetchone()[0]
            db.execute("UPDATE bookings SET status='cancelled' WHERE id=?",(bid,))
            if paid:
                db.execute("INSERT INTO payments(booking_id,kind,amount,note) VALUES(?,'refund',?,'Avtomatik qaytarim: tadbir sanasi o‘tgan')",(bid,paid))
                refunded+=1
        return len(expired),refunded
