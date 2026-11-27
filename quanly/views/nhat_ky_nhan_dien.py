
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils.dateparse import parse_date

from ..models import NhanVien, NhatKyNhanDien


@login_required
def nhat_ky_nhan_dien(request):
    ds = NhatKyNhanDien.objects.select_related(
        "nguoi_nhan"
    ).order_by("-thoi_gian")

    # Lọc theo nhân viên được AI nhận diện
    nv_id = request.GET.get("nhan_vien", "")
    if nv_id.isdigit():
        ds = ds.filter(nguoi_nhan_id=int(nv_id))

    # Lọc từ ngày
    tu_ngay = request.GET.get("tu_ngay", "")
    ngay_bat_dau = parse_date(tu_ngay)
    if ngay_bat_dau:
        ds = ds.filter(thoi_gian__date__gte=ngay_bat_dau)

    # Lọc đến ngày
    den_ngay = request.GET.get("den_ngay", "")
    ngay_ket_thuc = parse_date(den_ngay)
    if ngay_ket_thuc:
        ds = ds.filter(thoi_gian__date__lte=ngay_ket_thuc)

    context = {
        "ds_nhat_ky": ds,
        "ds_nhan_vien": NhanVien.objects.all().order_by("ma_nv"),
        "nv_chon": nv_id,
        "tu_ngay": tu_ngay,
        "den_ngay": den_ngay,
    }

    return render(request, "nhat_ky_nhan_dien.html", context)
