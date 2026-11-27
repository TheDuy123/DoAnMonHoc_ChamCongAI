from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
@never_cache
def dang_nhap(request):
    if request.method == 'POST':

        ten_dang_nhap = request.POST.get('username')
        mat_khau = request.POST.get('password')

        tai_khoan = authenticate(
            request,
            username=ten_dang_nhap,
            password=mat_khau
        )
        if tai_khoan is not None and tai_khoan.is_superuser:
            login(request, tai_khoan)
            return redirect('dashboard')
        else:
            thong_bao = 'Tên đăng nhập hoặc mật khẩu không đúng.'
            return render(request, 'login.html', {
                'thong_bao': thong_bao
            })
    return render(request, 'login.html')

@login_required(login_url='login')

def dashboard(request):
    return render(request, 'dashboard.html')
def dang_xuat(request):
    if request.method == 'POST':
        logout(request)
    return redirect('login')