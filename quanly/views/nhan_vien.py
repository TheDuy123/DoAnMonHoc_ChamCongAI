from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from ..models import NhanVien
from ..forms import NhanVienForm


@login_required
def nhan_vien(request):
    ds = (NhanVien.objects.select_related("ca_mac_dinh")
          .annotate(so_emb=Count("khuonmatembedding"))
          .order_by("ma_nv"))
    return render(request, "nhan_vien.html", {"ds": ds})


@login_required
def nhan_vien_form(request, pk=None):
    nv = get_object_or_404(NhanVien, pk=pk) if pk else None
    form = NhanVienForm(request.POST or None, instance=nv)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("nhan_vien")
    return render(request, "nhan_vien_form.html", {"form": form, "nv": nv})


@login_required
@require_POST
def nhan_vien_xoa(request, pk):
    get_object_or_404(NhanVien, pk=pk).delete()
    return redirect("nhan_vien")