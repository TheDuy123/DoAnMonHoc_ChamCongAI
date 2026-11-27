
# Register your models here.
from django.contrib import admin
from .models import CaLam, NhanVien, ChamCong, KhuonMatEmbedding

admin.site.register(CaLam)
admin.site.register(KhuonMatEmbedding)

@admin.register(NhanVien)
class NhanVienAdmin(admin.ModelAdmin):
    list_display = ("ma_nv", "ho_ten", "ca_mac_dinh", "dang_lam")
    search_fields = ("ma_nv", "ho_ten")

@admin.register(ChamCong)
class ChamCongAdmin(admin.ModelAdmin):
    list_display = ("nhan_vien", "gio_vao", "gio_ra", "ca", "muc_met")
    list_filter = ("ca",)

from .models import NhatKyNhanDien

@admin.register(NhatKyNhanDien)
class NhatKyNhanDienAdmin(admin.ModelAdmin):
    list_display = ("thoi_gian", "kich_ban", "nguoi_that", "nguoi_nhan", "sim_top1", "sim_top2", "diem_that")
    list_filter = ("kich_ban", "nguoi_that", "nguoi_nhan")
    date_hierarchy = "thoi_gian"