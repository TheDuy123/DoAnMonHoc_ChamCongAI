from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

THU_MUC = Path(__file__).resolve().parent / "onnx"
# (tên file, tỉ lệ crop quanh mặt)
MODELS = [
    ("2.7_80x80_MiniFASNetV2.onnx", 2.7),
    ("4_0_0_80x80_MiniFASNetV1SE.onnx", 4.0),
]
_phien = None


def _nap():
    global _phien
    if _phien is None:
        _phien = [(ort.InferenceSession(str(THU_MUC / ten),
                                        providers=["CPUExecutionProvider"]), tl)
                  for ten, tl in MODELS]
    return _phien


def _cat(img, bbox, ti_le, size=80):
    """Cắt vùng quanh mặt theo tỉ lệ, giống repo gốc. bbox = x1,y1,x2,y2."""
    h, w = img.shape[:2]
    x1, y1, x2, y2 = [float(v) for v in bbox]
    bw, bh = x2 - x1, y2 - y1
    ti_le = min((h - 1) / bh, (w - 1) / bw, ti_le)
    nw, nh = bw * ti_le, bh * ti_le
    cx, cy = x1 + bw / 2, y1 + bh / 2
    l, t = cx - nw / 2, cy - nh / 2
    r, b = cx + nw / 2, cy + nh / 2
    if l < 0: r -= l; l = 0
    if t < 0: b -= t; t = 0
    if r > w - 1: l -= r - (w - 1); r = w - 1
    if b > h - 1: t -= b - (h - 1); b = h - 1
    crop = img[int(t):int(b) + 1, int(l):int(r) + 1]
    return cv2.resize(crop, (size, size))


def _softmax(x):
    e = np.exp(x - x.max())
    return e / e.sum()


def la_nguoi_that(img, bbox):
    """Trả về điểm người thật (0-1). Càng cao càng giống người thật."""
    tong = 0.0
    for phien, ti_le in _nap():
        x = _cat(img, bbox, ti_le).astype(np.float32)   # BGR, 0-255
        x = x.transpose(2, 0, 1)[None]
        out = phien.run(None, {phien.get_inputs()[0].name: x})[0][0]
        tong += _softmax(out)[1]                          # lớp 1 = người thật
    return float(tong / len(_nap()))