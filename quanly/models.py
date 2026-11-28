from django.db import models
from datetime import timedelta
from django.utils import timezone
class CaLam(models.Model):
    ten = models.CharField(max_length=50)
    gio_bd = models.TimeField()
    gio_kt = models.TimeField()
    def __str__(self): return self.ten

class NhanVien(models.Model):
    ma_nv = models.CharField(max_length=20, unique=True)
    ho_ten = models.CharField(max_length=100)
    ca_mac_dinh = models.ForeignKey(CaLam, null=True, blank=True, on_delete=models.SET_NULL)
    dang_lam = models.BooleanField(default=True)
    def __str__(self): return f"{self.ma_nv} - {self.ho_ten}"

class ChamCong(models.Model):
    nhan_vien = models.ForeignKey(NhanVien, on_delete=models.CASCADE)
    gio_vao = models.DateTimeField()
    gio_ra = models.DateTimeField(null=True, blank=True)
    ca = models.ForeignKey(CaLam, null=True, blank=True, on_delete=models.SET_NULL)
    do_tin_cay = models.FloatField(null=True, blank=True)
    muc_met = models.IntegerField(null=True, blank=True)  
    ghi_chu = models.CharField(max_length=200, blank=True)
    @property
    def thieu_gio_ra(self):
        return self.gio_ra is None and timezone.now() - self.gio_vao > timedelta(hours=16)

class KhuonMatEmbedding(models.Model):
    nhan_vien = models.ForeignKey(NhanVien, on_delete=models.CASCADE)
    vector = models.JSONField()
    thuoc_tinh = models.CharField(max_length=20, default="khongdeo")

class NhatKyNhanDien(models.Model):
    nguoi_that = models.ForeignKey(NhanVien, null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name="nk_nguoi_that")  
    nguoi_nhan = models.ForeignKey(NhanVien, null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name="nk_nguoi_nhan") 
    sim_top1 = models.FloatField(null=True, blank=True)
    sim_top2 = models.FloatField(null=True, blank=True)
    diem_that = models.FloatField(null=True, blank=True)           # điểm anti-spoof
    kich_ban = models.CharField(max_length=50, blank=True)         # vd: "kinh, xa, toi", "anh_dien_thoai"
    thoi_gian = models.DateTimeField(auto_now_add=True)
    anh = models.ImageField(upload_to="nhat_ky/", null=True, blank=True)
    ear_tb = models.FloatField(null=True, blank=True)
    perclos = models.FloatField(null=True, blank=True)
    lan_cuoi_thay = models.DateTimeField(auto_now=True)
    ket_qua = models.CharField(max_length=30, default="Chưa xác định")
    class Meta:
        ordering = ["-thoi_gian"]