from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone
from datetime import datetime, timedelta
from ..models import NhanVien, ChamCong


def gio(c):
    return (c.gio_ra - c.gio_vao).total_seconds() / 3600 if c.gio_ra else 0

def tre_phut(c):
    """Số phút đi trễ so với giờ bắt đầu ca; 0 = đúng giờ; None = chưa gán ca."""
    if not c.ca:
        return None
    vao = timezone.localtime(c.gio_vao)
    bd = timezone.make_aware(datetime.combine(vao.date(), c.ca.gio_bd))
    p = (vao - bd).total_seconds() / 60
    return max(0, round(p))

@login_required
def dashboard(request):
    today = timezone.localdate()
    dau_tuan = today - timedelta(days=today.weekday())
    tu_ngay = min(dau_tuan, today - timedelta(days=6))
    ds = list(ChamCong.objects.filter(gio_vao__date__gte=tu_ngay)
              .select_related("nhan_vien", "ca"))
    d = lambda c: timezone.localtime(c.gio_vao).date()

    hom_nay = [c for c in ds if d(c) == today]
    gio_tuan = {}
    for c in ds:
        if d(c) >= dau_tuan:
            k = c.nhan_vien.ho_ten
            gio_tuan[k] = gio_tuan.get(k, 0) + gio(c)
    vuot48 = {k: round(v, 1) for k, v in gio_tuan.items() if v > 48}

    ngay = [today - timedelta(days=i) for i in range(6, -1, -1)]
    gio_ca = {}
    for c in ds:
        k = c.ca.ten if c.ca else "Chưa gán"
        gio_ca[k] = gio_ca.get(k, 0) + gio(c)
    met = [sum(1 for c in ds if c.muc_met == i) for i in range(1, 6)]

    tong = NhanVien.objects.filter(dang_lam=True).count()
    da_cham = len({c.nhan_vien_id for c in hom_nay})
    gan_day = list(ChamCong.objects.select_related("nhan_vien", "ca").order_by("-gio_vao")[:10])
    for c in gan_day:
        c.tre = tre_phut(c)
    di_tre = sum(1 for c in hom_nay if (tre_phut(c) or 0) > 0)
    ctx = {
        "tong_nv": tong,
        "da_cham": da_cham,
        "chua_cham": tong - da_cham,
        "met_cao": sum(1 for c in hom_nay if (c.muc_met or 0) >= 4),
        "vuot48": vuot48,
        "gan_day": ChamCong.objects.select_related("nhan_vien", "ca").order_by("-gio_vao")[:10],
        "chart": {
            "ngay": [x.strftime("%d/%m") for x in ngay],
            "gio_ngay": [round(sum(gio(c) for c in ds if d(c) == x), 1) for x in ngay],
            "ca_ten": list(gio_ca),
            "ca_gio": [round(v, 1) for v in gio_ca.values()],
            "met": met,
        },
    }
    return render(request, "dashboard.html", ctx)