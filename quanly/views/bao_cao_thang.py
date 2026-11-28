import csv
from collections import defaultdict

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from ..models import ChamCong
from ..tien_ich import tre_phut, som_phut


def _tinh(thang, nam):
    ds = (ChamCong.objects.filter(gio_vao__year=nam, gio_vao__month=thang)
          .select_related("nhan_vien", "ca"))
    kq = {}
    for c in ds:
        nv = c.nhan_vien
        r = kq.setdefault(nv.id, {"ma": nv.ma_nv, "ten": nv.ho_ten, "gio": 0, "ngay": set(),
                                  "tre": 0, "som": 0, "met": 0, "thieu": 0,
                                  "tuan": defaultdict(float)})
        vao = timezone.localtime(c.gio_vao)
        if (tre_phut(c) or 0) > 0:
            r["tre"] += 1
        if (c.muc_met or 0) >= 4:
            r["met"] += 1
        if c.gio_ra:
            h = (c.gio_ra - c.gio_vao).total_seconds() / 3600
            r["gio"] += h
            r["ngay"].add(vao.date())
            r["tuan"][vao.isocalendar()[:2]] += h
            if (som_phut(c) or 0) > 0:
                r["som"] += 1
        elif c.thieu_gio_ra:
            r["thieu"] += 1
    rows = []
    for r in kq.values():
        r["gio"] = round(r["gio"], 1)
        r["ngay"] = len(r["ngay"])
        r["vuot48"] = sum(1 for h in r["tuan"].values() if h > 48)
        rows.append(r)
    return sorted(rows, key=lambda r: r["ma"])


@login_required
def bao_cao_thang(request):
    hn = timezone.localdate()
    try:
        thang = int(request.GET.get("thang", hn.month))
        nam = int(request.GET.get("nam", hn.year))
    except ValueError:
        thang, nam = hn.month, hn.year
    rows = _tinh(thang, nam)

    if request.GET.get("xuat") == "csv":
        res = HttpResponse(content_type="text/csv; charset=utf-8-sig")
        res["Content-Disposition"] = f'attachment; filename="bao_cao_{nam}_{thang:02d}.csv"'
        w = csv.writer(res)
        w.writerow(["Mã NV", "Họ tên", "Tổng giờ", "Số ngày công", "Số lần trễ",
                    "Số lần về sớm", "Mệt cao", "Thiếu giờ ra", "Số tuần vượt 48h"])
        for r in rows:
            w.writerow([r["ma"], r["ten"], r["gio"], r["ngay"], r["tre"],
                        r["som"], r["met"], r["thieu"], r["vuot48"]])
        return res
    return render(request, "bao_cao_thang.html", {"rows": rows, "thang": thang, "nam": nam})