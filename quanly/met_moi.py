import numpy as np

EAR_NHAM = 0.21        # EAR dưới ngưỡng này = mắt nhắm (SẼ CHỈNH theo nhật ký)
EAR_TB_THAP = 0.22     # EAR trung vị dưới ngưỡng này = mắt lờ đờ
MOC_PERCLOS = (0.10, 0.25, 0.40, 0.60)


def danh_gia(ears):
    """Trả về (muc_met 1-5, perclos, ear_trung_vi). Thiếu dữ liệu -> (None, None, None)."""
    ears = [e for e in ears if e is not None]
    if len(ears) < 3:
        return None, None, None
    perclos = sum(e < EAR_NHAM for e in ears) / len(ears)
    ear_tv = float(np.median(ears))
    muc = 1 + sum(perclos >= t for t in MOC_PERCLOS)
    if ear_tv < EAR_TB_THAP and muc < 5:
        muc += 1
    return muc, round(perclos, 2), round(ear_tv, 3)