from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("login/", auth_views.LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    path("nhan-vien/", views.nhan_vien, name="nhan_vien"),
    path("nhan-vien/them/", views.nhan_vien_form, name="nhan_vien_them"),
    path("nhan-vien/<int:pk>/sua/", views.nhan_vien_form, name="nhan_vien_sua"),
    path("nhan-vien/<int:pk>/xoa/", views.nhan_vien_xoa, name="nhan_vien_xoa"),

    path("dang-ky/", views.dang_ky, name="dang_ky"),
    path("api/xoa/", views.api_xoa, name="api_xoa"),
    path("api/thu-anh/", views.api_thu_anh, name="api_thu_anh"),
    path("api/kiem-tra/", views.api_kiem_tra, name="api_kiem_tra"),

    path("cham-cong/", views.cham_cong, name="cham_cong"),
    path("api/cham-cong/", views.api_cham_cong, name="api_cham_cong"),
    path( "lich-su-cham-cong/",views.lich_su_cham_cong,name="lich_su_cham_cong"),
    path("nhat-ky-nhan-dien/",views.nhat_ky_nhan_dien,name="nhat_ky_nhan_dien"),
    path("bao-cao/", views.bao_cao_thang, name="bao_cao_thang"),
]