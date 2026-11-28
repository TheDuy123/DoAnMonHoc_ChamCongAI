import cv2
import numpy as np

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_POST

from ..models import NhanVien, KhuonMatEmbedding
from .. import face


def _doc_anh(request):
    data = np.frombuffer(request.FILES["image"].read(), np.uint8)
    return cv2.imdecode(data, cv2.IMREAD_COLOR)


@login_required
def dang_ky(request):
    return render(request, "dang_ky.html",
                  {"nhan_vien": NhanVien.objects.filter(dang_lam=True)})


@login_required
@require_POST
def api_xoa(request):
    KhuonMatEmbedding.objects.filter(
        nhan_vien_id=request.POST["nv"],
        thuoc_tinh=request.POST["thuoc_tinh"]).delete()
    return JsonResponse({"ok": True})


@login_required
@require_POST
def api_thu_anh(request):
    nv = get_object_or_404(NhanVien, id=request.POST["nv"])
    loai = request.POST.get("loai", "thang")
    kq, loi = face.phan_tich(
        _doc_anh(request),
        loai=loai,
        khoang=request.POST.get("khoang", "gan"),
        kiem_that=(loai == "thang"))      # chỉ kiểm ở bước nhìn thẳng cho ổn định
    if loi:
        return JsonResponse({"ok": False, "msg": loi})
    d = kq.get("diem_that")
    if d is not None and d < face.NGUONG_THAT:
        return JsonResponse({"ok": False, "msg": "Nghi ngờ ảnh giả, không đăng ký"})
    # Không cho trùng với nhân viên khác
    khac = list(KhuonMatEmbedding.objects.exclude(nhan_vien=nv).values_list("vector", flat=True))
    if khac:
        sims = np.array(khac) @ np.array(kq["emb"])
        if sims.max() >= face.NGUONG:
            return JsonResponse({"ok": False,
                                 "msg": "Khuôn mặt giống nhân viên khác, kiểm tra lại người được chọn"})
    KhuonMatEmbedding.objects.create(nhan_vien=nv, vector=kq["emb"], thuoc_tinh=request.POST["thuoc_tinh"])
    tong = KhuonMatEmbedding.objects.filter( nhan_vien=nv, thuoc_tinh=request.POST["thuoc_tinh"]).count()
    return JsonResponse({"ok": True, "msg": "Đạt", "tong": tong})
@login_required
@require_POST
def api_kiem_tra(request):
    kq, loi = face.phan_tich(
        _doc_anh(request), loai="thang",
        khoang=request.POST.get("khoang", "gan"))
    if loi:
        return JsonResponse({"ok": False, "msg": loi})
    qs = KhuonMatEmbedding.objects.filter(
        nhan_vien_id=request.POST["nv"], thuoc_tinh=request.POST["thuoc_tinh"])
    if not qs.exists():
        return JsonResponse({"ok": False, "msg": "Chưa có embedding nào"})
    embs = np.array([e.vector for e in qs])
    sim = float((embs @ np.array(kq["emb"])).max())
    return JsonResponse({"ok": sim >= face.NGUONG, "sim": round(sim, 2),
                         "msg": f"Độ giống: {sim:.2f}"})