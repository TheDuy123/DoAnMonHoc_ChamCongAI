from datetime import datetime, timedelta
from django.utils import timezone

def moc_ca(c):
    vao = timezone.localtime(c.gio_vao)
    ngay = vao.date()
    bd = timezone.make_aware(datetime.combine(ngay, c.ca.gio_bd))
    kt = timezone.make_aware(datetime.combine(ngay, c.ca.gio_kt))
    if c.ca.gio_kt <= c.ca.gio_bd:
        kt += timedelta(days=1)
        if vao.time() < c.ca.gio_kt:   # vào sau nửa đêm: thuộc ca của hôm trước
            bd -= timedelta(days=1)
            kt -= timedelta(days=1)
    return bd, kt

def tre_phut(c):
    if not c.ca:
        return None
    bd, _ = moc_ca(c)
    return max(0, round((timezone.localtime(c.gio_vao) - bd).total_seconds() / 60))

def som_phut(c):
    if not c.ca or not c.gio_ra:
        return None
    _, kt = moc_ca(c)
    return max(0, round((kt - timezone.localtime(c.gio_ra)).total_seconds() / 60))