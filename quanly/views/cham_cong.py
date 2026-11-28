import cv2
import numpy as np
from collections import Counter
from datetime import timedelta
from django.contrib.auth.decorators import login_required
from django.core.files.base import ContentFile
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_POST
from ..models import NhanVien, KhuonMatEmbedding, ChamCong, NhatKyNhanDien
from .. import face
from .. import met_moi
CACH_BIET = 0.10
TI_LE_PHIEU = 0.6
CHONG_TRUNG_PHUT = 2#2
RA_TOI_THIEU_PHUT = 10#30
CA_TOI_DA_GIO = 16
GIOI_HAN_TUAN_GIO = 48 
def _giai_ma(f):
    return cv2.imdecode(
        np.frombuffer(f.read(), np.uint8),
        cv2.IMREAD_COLOR
    )

def _top2(emb, M, ids):
    sims = M @ emb
    tot = {}

    for i, s in zip(ids, sims):
        if s > tot.get(i, -1):
            tot[i] = float(s)
    xep = sorted(tot.items(), key=lambda x: -x[1])
    return (
        xep[0][0],
        xep[0][1],
        xep[1][1] if len(xep) > 1 else 0.0
    )

def _ghi_cong(nv, do_tin_cay, muc_met=None):
    """Trả về ('vao'|'ra'|'trung', bản ghi)."""
    now = timezone.now()
    gan = ChamCong.objects.filter(nhan_vien=nv).order_by("-gio_vao").first()
    if gan:
        moc = gan.gio_ra or gan.gio_vao
        if now - moc < timedelta(minutes=CHONG_TRUNG_PHUT):
            return "trung", gan
        if gan.gio_ra is None and now - gan.gio_vao < timedelta(hours=CA_TOI_DA_GIO):
            if now - gan.gio_vao < timedelta(minutes=RA_TOI_THIEU_PHUT):
                return "trung", gan       
            gan.gio_ra = now
            if muc_met:
                gan.muc_met = max(gan.muc_met or 0, muc_met)
            gan.save(update_fields=["gio_ra", "muc_met"])
            return "ra", gan
    cc = ChamCong.objects.create(nhan_vien=nv, gio_vao=now, ca=nv.ca_mac_dinh,
                                 do_tin_cay=do_tin_cay, muc_met=muc_met)
    return "vao", cc

def _ghi_nhat_ky(nv_id, s1, s2, diem_that,ear_tv, perclos, anh, ket_qua):
    now = timezone.now()
    nk = (NhatKyNhanDien.objects
          .filter(nguoi_nhan_id=nv_id, ket_qua=ket_qua,
                  lan_cuoi_thay__gte=now - timedelta(seconds=15))
          .order_by("-lan_cuoi_thay").first())
    if nk:
        # Cập nhật nhật ký đang có
        nk.sim_top1 = s1
        nk.sim_top2 = s2
        nk.diem_that = diem_that
        nk.ear_tb = ear_tv
        nk.perclos = perclos
        nk.save(update_fields=[
            "sim_top1",
            "sim_top2",
            "diem_that",
            "ear_tb",
            "perclos",
            "lan_cuoi_thay"
        ])
    else:
        # Tạo nhật ký mới
        nk = NhatKyNhanDien(
            nguoi_nhan_id=nv_id,
            sim_top1=s1,
            sim_top2=s2,
            diem_that=diem_that,
            ear_tb=ear_tv,
            perclos=perclos,
            ket_qua=ket_qua
        )
        ok, buf = cv2.imencode(".jpg", anh)
        if ok:
            nk.anh.save(
                "nk.jpg",
                ContentFile(buf.tobytes()),
                save=False
            )
        nk.save()
    return nk

@login_required
def cham_cong(request):
    return render(
        request,
        "cham_cong.html",
        {"nhan_vien": NhanVien.objects.filter(dang_lam=True)}
    )
def gio_trong_tuan(nv):
    """Tổng giờ làm (các ca đã ra) từ thứ Hai đầu tuần đến nay."""
    hom_nay = timezone.localdate()
    dau_tuan = hom_nay - timedelta(days=hom_nay.weekday())
    ds = ChamCong.objects.filter(nhan_vien=nv, gio_vao__date__gte=dau_tuan,
                                 gio_ra__isnull=False)
    return sum((c.gio_ra - c.gio_vao).total_seconds() for c in ds) / 3600
@login_required
@require_POST
def api_cham_cong(request):
    rows = list(
        KhuonMatEmbedding.objects.filter(
            nhan_vien__dang_lam=True
        ).values_list("nhan_vien_id", "vector")
    )
    if not rows:
        return JsonResponse({
            "ok": False,
            "msg": "Chưa có khuôn mặt nào được đăng ký"
        })
    ids = [r[0] for r in rows]
    M = np.array([r[1] for r in rows])
    # Phân tích các khung hình
    phieu = []
    loi_cuoi = "Không thấy mặt"
    for f in request.FILES.getlist("images"):
        img = _giai_ma(f)
        if img is None:
            continue
        kq, loi = face.phan_tich(
            img,
            loai="thang",
            khoang="xa",
            kiem_that=True
        )
        if loi:
            loi_cuoi = loi
            continue
        nv_id, s1, s2 = _top2(
            np.array(kq["emb"]),
            M,
            ids
        )
        phieu.append({
            "nv": nv_id,
            "s1": s1,
            "s2": s2,
            "img": img,
            "ear": kq.get("ear"),
            "that": kq.get("diem_that")
        })
    if not phieu:
        return JsonResponse({
            "ok": False,
            "trong": True,
            "msg": loi_cuoi
        })
    # Bỏ phiếu nhận diện
    hop_le = [
        p["nv"] for p in phieu
        if p["s1"] >= face.NGUONG
        and p["s1"] - p["s2"] >= CACH_BIET
    ]
    nv_id = None
    if hop_le:
        ung_vien, so = Counter(hop_le).most_common(1)[0]
        if so / len(phieu) >= TI_LE_PHIEU:
            nv_id = ung_vien
    tot_nhat = max(phieu, key=lambda p: p["s1"])
    if nv_id:
        cua_nv = [
            p for p in phieu
            if p["nv"] == nv_id
        ]
        s1 = float(np.mean([p["s1"] for p in cua_nv]))
        s2 = float(np.mean([p["s2"] for p in cua_nv]))
    else:
        cua_nv = phieu
        s1 = tot_nhat["s1"]
        s2 = tot_nhat["s2"]

    # Đánh giá mệt mỏi
    muc, perclos, ear_tv = met_moi.danh_gia(
        [p["ear"] for p in cua_nv]
    )
    # Điểm anti-spoof
    diem = [
        p["that"] for p in cua_nv
        if p["that"] is not None
    ]
    diem_that = float(np.mean(diem)) if diem else None

    # Kiểm tra ảnh giả
    if (
        nv_id
        and diem_that is not None
        and diem_that < face.NGUONG_THAT
    ):
        _ghi_nhat_ky(
            nv_id,
            s1,
            s2,
            diem_that,
            ear_tv,
            perclos,
            tot_nhat["img"],
            "Nghi ngờ ảnh giả"
        )
        return JsonResponse({
            "ok": False,
            "msg": "Nghi ngờ ảnh giả, không chấm công"
        })
    # Không nhận diện được nhân viên
    if not nv_id:
        _ghi_nhat_ky(
            None,
            s1,
            s2,
            diem_that,
            ear_tv,
            perclos,
            tot_nhat["img"],
            "Không nhận diện"
        )
        return JsonResponse({
            "ok": False,
            "msg": "Không nhận ra, hãy thử lại"
        })
    # Nhận diện thành công
    _ghi_nhat_ky(
        nv_id,
        s1,
        s2,
        diem_that,
        ear_tv,
        perclos,
        tot_nhat["img"],
        "Thành công"
    )
    # Chấm công
    nv = NhanVien.objects.get(id=nv_id)
    hd, _ = _ghi_cong(nv, s1, muc)     
    gio_tuan = gio_trong_tuan(nv)
    return JsonResponse({
        "ok": True,
        "ten": nv.ho_ten,
        "hanh_dong": hd,
        "sim": round(s1, 2),
        "muc_met": muc,
        "gio_tuan": round(gio_tuan, 1),
        "vuot_gio": gio_tuan > GIOI_HAN_TUAN_GIO,
    })
