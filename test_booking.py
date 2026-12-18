import os
import tempfile
import unittest
from datetime import date, timedelta

import booking

class BookingWorkflowTests(unittest.TestCase):
    def setUp(self):
        fd,self.path=tempfile.mkstemp(suffix='.db'); os.close(fd); booking.migrate(self.path)
        self.event=(date.today()+timedelta(days=45)).isoformat()
    def tearDown(self): os.unlink(self.path)

    def test_booking_to_post_event_balance(self):
        bid=booking.book('Ali Valiyev','+998901234567',self.event,'Katta zal','Premium',200,path=self.path)
        with booking.connect(self.path) as db:
            row=db.execute('SELECT * FROM bookings WHERE id=?',(bid,)).fetchone()
            self.assertEqual((row['total_amount'],row['deposit_required']),(50_000_000,25_000_000))
            self.assertEqual(db.execute('SELECT kind,amount FROM payments WHERE booking_id=?',(bid,)).fetchall()[0]['kind'],'deposit')
        self.assertEqual(booking.record_balance(bid,self.path),25_000_000)
        with booking.connect(self.path) as db:
            self.assertEqual(db.execute('SELECT status FROM bookings WHERE id=?',(bid,)).fetchone()[0],'completed')
            self.assertEqual(db.execute('SELECT SUM(amount) FROM payments WHERE booking_id=? AND kind IN (\'deposit\',\'balance\')',(bid,)).fetchone()[0],50_000_000)

    def test_booking_cancel_full_refund_and_room_rebook(self):
        bid=booking.book('Zarina','+998911112233',self.event,'Kichik zal','Standart',100,path=self.path)
        with self.assertRaises(ValueError): booking.book('Other','+998922223344',self.event,'Kichik zal','Standart',100,path=self.path)
        self.assertEqual(booking.cancel_booking(bid,self.path),7_500_000)
        with booking.connect(self.path) as db:
            kinds=[r['kind'] for r in db.execute('SELECT kind FROM payments WHERE booking_id=? ORDER BY id',(bid,))]
            self.assertEqual(kinds,['deposit','refund'])
        # Cancelled date is released; same day can be booked again.
        booking.book('Other','+998922223344',self.event,'Kichik zal','Standart',100,path=self.path)

    def test_capacity_and_one_month_rule(self):
        with self.assertRaisesRegex(ValueError,'sig‘im'):
            booking.book('A','1',self.event,'Kichik zal','Standart',151,path=self.path)
        with self.assertRaisesRegex(ValueError,'30 kun'):
            booking.book('A','1',(date.today()+timedelta(days=29)).isoformat(),'Katta zal','Standart',10,path=self.path)

    def test_past_event_is_auto_cancelled_and_refunded(self):
        bid=booking.book('Dilshod','+998901010101',self.event,'Katta zal','Standart',80,path=self.path)
        after_event=date.fromisoformat(self.event)+timedelta(days=1)
        self.assertEqual(booking.expire_bookings(self.path,today=after_event),(1,1))
        with booking.connect(self.path) as db:
            self.assertEqual(db.execute('SELECT status FROM bookings WHERE id=?',(bid,)).fetchone()[0],'cancelled')
            payments=db.execute('SELECT kind,amount FROM payments WHERE booking_id=? ORDER BY id',(bid,)).fetchall()
            self.assertEqual([(p['kind'],p['amount']) for p in payments],[('deposit',6_000_000),('refund',6_000_000)])
        self.assertEqual(booking.expire_bookings(self.path,today=after_event),(0,0))

if __name__=='__main__': unittest.main()
