# Hệ thống chấm công bằng nhận diện khuôn mặt

Ứng dụng web xây dựng bằng **Django**, cho phép chấm công nhân viên bằng khuôn mặt qua camera, kèm các chức năng chống giả mạo, ước lượng mức độ mệt mỏi và báo cáo giờ làm.

## 1. Tính năng chính

- **Quản lý nhân viên**: thêm, sửa, xóa nhân viên; gán ca làm mặc định; xem số embedding đã đăng ký.
- **Đăng ký khuôn mặt**: thu thập nhiều ảnh theo 5 tư thế (nhìn thẳng, quay trái, quay phải, ngẩng, cúi). Hỗ trợ đăng ký theo trạng thái (không đeo gì / kính), khoảng cách (gần / xa) và điều kiện ánh sáng. Mỗi ảnh được kiểm tra chất lượng (độ tin cậy phát hiện, kích thước mặt, độ nét, góc đầu) trước khi lưu.
- **Chấm công tự động**: camera chụp liên tiếp 6 khung hình, hệ thống nhận diện bằng bỏ phiếu và tự xác định hành động vào ca, ra ca hoặc chấm công trùng.
- **Chống giả mạo (anti-spoofing)**: sử dụng 2 mô hình MiniFASNet (ONNX) để tính điểm người thật; từ chối chấm công khi điểm thấp hơn ngưỡng.
- **Đánh giá mệt mỏi**: tính EAR (Eye Aspect Ratio) và PERCLOS từ landmark khuôn mặt, quy đổi thành mức mệt từ 1 đến 5.
- **Dashboard**: thống kê số nhân viên, đã chấm công, đi trễ, mệt cao, vượt 48 giờ/tuần; biểu đồ giờ làm 7 ngày, giờ làm theo ca, phân bố mức mệt.
- **Lịch sử chấm công** và **nhật ký nhận diện** (có ảnh), hỗ trợ lọc theo nhân viên và khoảng ngày.
- **Báo cáo tháng**: tổng giờ, ngày công, số lần trễ, về sớm, mệt cao, thiếu giờ ra, số tuần vượt 48 giờ; xuất CSV.

## 2. Công nghệ sử dụng

| Thành phần | Công nghệ |
|---|---|
| Backend | Django (Python) |
| Nhận diện khuôn mặt | InsightFace (mô hình `buffalo_l`) |
| Xử lý ảnh | OpenCV, NumPy |
| Chống giả mạo | ONNX Runtime, MiniFASNetV2 và MiniFASNetV1SE |
| Giao diện | Django Template, JavaScript, Chart.js |
| Cơ sở dữ liệu | Theo cấu hình `DATABASES` trong `settings.py` |

## 3. Cấu trúc thư mục

> Điều chỉnh tên thư mục cho khớp với dự án thực tế.

```
<ten_app>/
├── models.py              # CaLam, NhanVien, ChamCong, KhuonMatEmbedding, NhatKyNhanDien
├── forms.py               # NhanVienForm
├── admin.py
├── urls.py
├── face.py                # Phát hiện mặt, kiểm tra chất lượng, trích xuất embedding, EAR
├── anti_spoof.py          # Chống giả mạo (ONNX)
├── met_moi.py             # Đánh giá mệt mỏi (EAR, PERCLOS)
├── tien_ich.py            # Tính đi trễ, về sớm theo ca
├── onnx/                  # Chứa 2 file mô hình anti-spoof (xem mục 4)
├── views/
│   ├── dashboard.py
│   ├── nhan_vien.py
│   ├── khuon_mat.py       # Đăng ký khuôn mặt
│   ├── cham_cong.py       # API chấm công
│   ├── lich_su_cham_cong.py
│   ├── nhat_ky_nhan_dien.py
│   └── bao_cao_thang.py
└── templates/
    ├── base.html, login.html, dashboard.html
    ├── nhan_vien.html, nhan_vien_form.html
    ├── dang_ky.html, cham_cong.html
    ├── lich_su_cham_cong.html, nhat_ky_nhan_dien.html
    └── bao_cao_thang.html
```

## 4. Cài đặt

### 4.1. Yêu cầu

- Python 3.9 trở lên (khuyến nghị dùng môi trường ảo).
- Webcam.
- Trình duyệt cho phép truy cập camera (cần `localhost` hoặc HTTPS).

### 4.2. Các bước

```bash
# 1. Tạo và kích hoạt môi trường ảo
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / macOS

# 2. Cài đặt thư viện
pip install django numpy opencv-python insightface onnxruntime pillow

# 3. Khởi tạo cơ sở dữ liệu
python manage.py makemigrations
python manage.py migrate

# 4. Tạo tài khoản quản trị
python manage.py createsuperuser

# 5. Chạy máy chủ
python manage.py runserver
```

Truy cập `http://127.0.0.1:8000/` và đăng nhập bằng tài khoản vừa tạo.

### 4.3. Mô hình anti-spoofing

Đặt hai file ONNX vào thư mục `onnx/` cạnh `anti_spoof.py`:

- `2.7_80x80_MiniFASNetV2.onnx`
- `4_0_0_80x80_MiniFASNetV1SE.onnx`

Mô hình `buffalo_l` của InsightFace được tải tự động ở lần chạy đầu tiên (cần kết nối Internet).

### 4.4. Cấu hình `settings.py`

- Khai báo app trong `INSTALLED_APPS`.
- Cấu hình `LOGIN_URL`, `LOGIN_REDIRECT_URL` nếu cần.
- Vì `NhatKyNhanDien.anh` là `ImageField`, cần khai báo `MEDIA_URL`, `MEDIA_ROOT` và cấu hình phục vụ file media khi chạy ở chế độ phát triển.
- Đặt `TIME_ZONE` và `USE_TZ = True` cho đúng múi giờ để tính đi trễ, về sớm chính xác.

## 5. Hướng dẫn sử dụng

1. **Tạo ca làm** trong trang Admin (`/admin/`), mô hình *CaLam* (tên ca, giờ bắt đầu, giờ kết thúc). Ca qua đêm được hỗ trợ.
2. **Thêm nhân viên** tại `/nhan-vien/` và gán ca mặc định.
3. **Đăng ký khuôn mặt** tại `/dang-ky/`: chọn nhân viên, trạng thái, khoảng cách, ánh sáng, rồi bấm "Bắt đầu lượt đăng ký" và làm theo hướng dẫn. Nên thực hiện 3 đến 4 lượt ở các điều kiện khác nhau (gần/xa, sáng thường/yếu).
4. **Chấm công** tại `/cham-cong/`: nhân viên đứng trước camera, hệ thống tự nhận diện và hiển thị kết quả.
5. **Theo dõi** qua Dashboard, lịch sử chấm công, nhật ký nhận diện và báo cáo tháng (`/bao-cao/`).

## 6. Các đường dẫn (URL)

| Đường dẫn | Chức năng |
|---|---|
| `/` | Dashboard |
| `/login/`, `/logout/` | Đăng nhập, đăng xuất |
| `/nhan-vien/` | Danh sách, thêm, sửa, xóa nhân viên |
| `/dang-ky/` | Đăng ký khuôn mặt |
| `/cham-cong/` | Màn hình chấm công |
| `/lich-su-cham-cong/` | Lịch sử chấm công |
| `/nhat-ky-nhan-dien/` | Nhật ký nhận diện |
| `/bao-cao/` | Báo cáo tháng (hỗ trợ `?xuat=csv`) |
| `/api/xoa/`, `/api/thu-anh/`, `/api/kiem-tra/` | API đăng ký khuôn mặt |
| `/api/cham-cong/` | API chấm công |

## 7. Tham số cấu hình quan trọng

**`face.py`**

| Tham số | Giá trị | Ý nghĩa |
|---|---|---|
| `NGUONG` | 0.40 | Ngưỡng độ tương đồng cosine tối thiểu để chấp nhận |
| `NGUONG_THAT` | 0.40 | Điểm người thật tối thiểu (anti-spoof) |
| `DET_MIN` | 0.6 | Độ tin cậy phát hiện mặt tối thiểu |
| `MAT_MIN` | gần: 150 px, xa: 110 px | Chiều rộng mặt tối thiểu |
| `MO_MIN` | 10 | Ngưỡng độ nét (phương sai Laplacian) |

**`views/cham_cong.py`**

| Tham số | Giá trị | Ý nghĩa |
|---|---|---|
| `CACH_BIET` | 0.10 | Chênh lệch tối thiểu giữa ứng viên top 1 và top 2 |
| `TI_LE_PHIEU` | 0.6 | Tỉ lệ khung hình cùng một ứng viên để chấp nhận |
| `CHONG_TRUNG_PHUT` | 2 | Thời gian chống chấm công trùng (phút) |
| `RA_TOI_THIEU_PHUT` | 10 | Thời gian tối thiểu từ lúc vào đến lúc ra (phút) |
| `CA_TOI_DA_GIO` | 16 | Quá thời gian này mà chưa ra thì tính là thiếu giờ ra |

**`met_moi.py`**

| Tham số | Giá trị | Ý nghĩa |
|---|---|---|
| `EAR_NHAM` | 0.21 | EAR dưới ngưỡng này được xem là mắt nhắm |
| `EAR_TB_THAP` | 0.22 | EAR trung vị thấp, tăng thêm một mức mệt |
| `MOC_PERCLOS` | 0.10 / 0.25 / 0.40 / 0.60 | Các mốc PERCLOS để xác định mức mệt |

Các ngưỡng nên được hiệu chỉnh lại theo camera và môi trường triển khai thực tế.

## 8. Nguyên lý nhận diện

1. Phát hiện mặt và trích xuất vector đặc trưng (embedding) bằng InsightFace.
2. So khớp với các embedding đã đăng ký bằng độ tương đồng cosine; mỗi nhân viên lấy giá trị lớn nhất.
3. Bỏ phiếu trên 6 khung hình; chỉ chấp nhận khi vượt `NGUONG`, đủ cách biệt top 1 và top 2, và đạt tỉ lệ phiếu tối thiểu.
4. Kiểm tra điểm người thật trước khi ghi nhận chấm công.
5. Ghi nhật ký nhận diện, sau đó ghi giờ vào hoặc giờ ra.

## 9. Lưu ý bảo mật và quyền riêng tư

- Embedding và ảnh nhật ký là dữ liệu sinh trắc học, cần được bảo vệ và chỉ lưu khi có sự đồng ý của nhân viên.
- Toàn bộ trang và API đều yêu cầu đăng nhập (`login_required`).
- Khi triển khai thực tế, cần đặt `DEBUG = False`, cấu hình `ALLOWED_HOSTS`, `SECRET_KEY` riêng và sử dụng HTTPS.
- Xóa nhân viên sẽ xóa luôn dữ liệu chấm công và khuôn mặt đã đăng ký.

## 10. Hạn chế hiện tại

- Chưa có bộ kiểm thử tự động (`tests.py` còn trống).
- Mô hình chạy trên CPU nên tốc độ phụ thuộc cấu hình máy.
- Các ngưỡng nhận diện, anti-spoofing và mệt mỏi chưa được đánh giá định lượng trên tập dữ liệu lớn.

## 11. Giấy phép

Bổ sung thông tin giấy phép và nhóm thực hiện tại đây.
