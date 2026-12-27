import sys; sys.path.insert(0,'src')
from datetime import date
from bot import TOURS,SKIPPERS,free_dates,calendar_keyboard,Store,confirmation
def test_free_dates_excludes_booked():
    assert date(2027,9,15) not in free_dates(TOURS[0],{date(2027,9,15)})
def test_calendar_marks_free():
    kb=calendar_keyboard(2027,9,{date(2027,9,15)})
    texts=[b['text'] for r in kb['inline_keyboard'] for b in r]
    assert '✅15' in texts
def test_booking_admin_confirm(tmp_path=None):
    s=Store(':memory:'); bid=s.book(TOURS[0].id,SKIPPERS[0].id,date(2027,9,16),'Guest',1); s.decide(bid,True)
    assert date(2027,9,16) in s.booked_dates(TOURS[0].id)
def test_confirmation_text():
    assert 'Вы записаны' in confirmation(TOURS[0],SKIPPERS[1],date(2027,9,15),'Анна')
if __name__=='__main__':
    test_free_dates_excludes_booked(); test_calendar_marks_free(); test_booking_admin_confirm(); test_confirmation_text(); print('4 tests OK')
