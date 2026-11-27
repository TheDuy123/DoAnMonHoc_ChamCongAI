from django import forms
from .models import NhanVien

class NhanVienForm(forms.ModelForm):
    class Meta:
        model = NhanVien
        fields = ["ma_nv", "ho_ten", "ca_mac_dinh", "dang_lam"]
        labels = {
            "ma_nv": "Mã nhân viên",
            "ho_ten": "Họ tên",
            "ca_mac_dinh": "Ca mặc định",
            "dang_lam": "Đang làm",
        }