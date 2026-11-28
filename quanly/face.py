import cv2
import numpy as np
from insightface.app import FaceAnalysis

from . import anti_spoof

NGUONG = 0.4          # độ giống tối thiểu (cosine) để coi là cùng một người
NGUONG_THAT = 0.4      # điểm người thật tối thiểu. Đặt 0.0 để chỉ ghi nhật ký, không chặn
DET_MIN = 0.6          # độ tin cậy phát hiện mặt tối thiểu
MAT_MIN = {"gan": 150, "xa": 110}   # chiều rộng mặt tối thiểu (px) theo khoảng cách
MO_MIN = 10            # ngưỡng độ nét (Laplacian)
_app = None

def get_app():
    global _app
    if _app is None:
        _app = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
        _app.prepare(ctx_id=0, det_size=(640, 640))
    return _app


def _kiem_tra_goc(loai, pitch, yaw):
    ay, ap = abs(yaw), abs(pitch)
    if loai == "thang":
        if ay > 15 or ap > 20:
            return "Hãy nhìn thẳng vào camera"
    elif loai == "ngang":
        if ay < 15:
            return "Quay thêm một chút"
        if ay > 45:
            return "Quay quá nhiều, quay nhẹ lại"
        if ap > 20:
            return "Giữ đầu ngang, đừng ngẩng/cúi"
    elif loai == "doc":
        if ap < 8:
            return "Ngẩng hoặc cúi thêm một chút"
        if ap > 35:
            return "Quá nhiều, nhẹ lại"
        if ay > 20:
            return "Giữ mặt hướng thẳng, chỉ ngẩng/cúi"
    return None


def _ear_mot(p):
    d = np.linalg.norm
    return (d(p[1] - p[5]) + d(p[2] - p[4])) / (2.0 * d(p[0] - p[3]) + 1e-6)


def tinh_ear(f):
    lm = getattr(f, "landmark_3d_68", None)
    if lm is None:
        return None
    lm = np.asarray(lm)[:, :2]
    return float((_ear_mot(lm[36:42]) + _ear_mot(lm[42:48])) / 2)


def phan_tich(img, loai="thang", khoang="gan", kiem_that=False):
    """Trả về (kết quả, lỗi). Nếu đạt chất lượng thì lỗi = None.
    loai: thang | ngang | doc.  khoang: gan | xa.
    kiem_that=True: tính thêm điểm anti-spoof (khóa "diem_that"), KHÔNG tự chặn."""
    if img is None:
        return None, "Không đọc được ảnh"
    faces = get_app().get(img)
    lon = [x for x in faces if x.bbox[2] - x.bbox[0] >= MAT_MIN.get(khoang, 150)]
    if len(lon) > 1:
        return None, "Chỉ một người đứng trước camera"
    if not faces:
        return None, "Không thấy mặt, hãy nhìn vào camera"
    f = max(faces, key=lambda x: (x.bbox[2] - x.bbox[0]) * (x.bbox[3] - x.bbox[1]))
    x1, y1, x2, y2 = [max(int(v), 0) for v in f.bbox]

    if f.det_score < DET_MIN:
        return None, "Mặt chưa rõ, kiểm tra ánh sáng"
    if x2 - x1 < MAT_MIN.get(khoang, 150):
        return None, "Mặt quá nhỏ, lại gần camera hơn"
    crop = img[y1:y2, x1:x2]
    if crop.size == 0:
        return None, "Mặt nằm sát mép khung hình"
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    if cv2.Laplacian(gray, cv2.CV_64F).var() < MO_MIN:
        return None, "Ảnh quá mờ, giữ yên đầu"

    pitch, yaw, roll = f.pose
    loi = _kiem_tra_goc(loai, pitch, yaw)
    if loi:
        return None, loi

    kq = {"emb": f.normed_embedding.tolist(),
          "pitch": float(pitch), "yaw": float(yaw),
          "ear": tinh_ear(f)}
    if kiem_that:
        kq["diem_that"] = anti_spoof.la_nguoi_that(img, f.bbox)
    return kq, None