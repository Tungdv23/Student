# Hướng dẫn cài đặt và chạy Student Portal trên Windows

Student Portal là ứng dụng demo tra cứu hồ sơ sinh viên và học phí. Ứng dụng chạy trên máy cục bộ và có sẵn dữ liệu mẫu cho 10 sinh viên.

## 1. Chuẩn bị mã nguồn và Python

1. Giải nén gói mã nguồn do nhóm bàn giao.
2. Mở thư mục có đủ ba thư mục con `StudentIntegration`, `finance` và `portal`. Đây là thư mục gốc dùng cho các lệnh bên dưới.
3. Cài Python 3.11 trở lên nếu máy chưa có. [Trang tải Python cho Windows](https://www.python.org/downloads/windows/).
4. Mở PowerShell ngay tại thư mục gốc. Trong File Explorer, có thể gõ `powershell` vào thanh địa chỉ rồi nhấn Enter.

## 2. Cài thư viện lần đầu

Chạy trong PowerShell tại thư mục gốc. Bước cài thư viện cần kết nối Internet.

```powershell
python --version
python -m venv ./portal/.venv
./portal/.venv/Scripts/python.exe -m pip install -r ./portal/requirements.txt
```

Sau khi cài xong, dùng lại môi trường này cho các lần chạy tiếp theo. Nếu Windows nhận lệnh `py` thay cho `python`, dùng `py --version` và `py -m venv ./portal/.venv` cho hai lệnh đầu.

## 3. Khởi động ba dịch vụ

Mở **ba cửa sổ PowerShell tại thư mục gốc**. Chạy từng khối lệnh ở một cửa sổ riêng và giữ cả ba cửa sổ mở.

### Cửa sổ 1 — Academic API, cổng 5001

```powershell
./portal/.venv/Scripts/python.exe ./StudentIntegration/academic/app.py
```

Academic tự tạo cơ sở dữ liệu mẫu khi khởi động lần đầu.

### Cửa sổ 2 — Finance API, cổng 5002

```powershell
./portal/.venv/Scripts/python.exe ./finance/create_database.py
cd ./finance
../portal/.venv/Scripts/python.exe -m flask --app finance_sever run --port 5002
```

Lệnh đầu nạp học phí mẫu vào SQLite. Tên `finance_sever` khớp với tên tệp trong mã nguồn.

### Cửa sổ 3 — Student Portal, cổng 5000

```powershell
$env:PORTAL_DEMO = '0'
$env:ACADEMIC_API_URL = 'http://127.0.0.1:5001'
$env:FINANCE_API_URL = 'http://127.0.0.1:5002'
./portal/.venv/Scripts/python.exe ./portal/app.py
```

Chờ cả ba cửa sổ hiển thị dòng `Running on`, sau đó mở [Student Portal](http://127.0.0.1:5000/) trong trình duyệt.

## 4. Kiểm tra trên giao diện

| Thao tác | Kết quả mong đợi |
| --- | --- |
| Mở trang chủ | Có 10 sinh viên với mã từ `B24DCCC281` đến `B24DCCC290`. |
| Tìm `B24DCCC282` rồi bấm **Xem chi tiết** | Hồ sơ và học phí hiển thị cùng trang. Số tiền còn phải đóng là 2.000.000 VNĐ. |
| Mở [hồ sơ Nguyễn Minh Anh](http://127.0.0.1:5000/students/1) | Mã `B24DCCC281`, đã đóng đủ 20.000.000 VNĐ. |
| Nhấn **Ctrl+C** ở cửa sổ Finance rồi tải lại trang chi tiết | Hồ sơ vẫn hiển thị. Phần học phí báo **Không kết nối được với Finance API**. |

Để khôi phục Finance sau ca kiểm tra cuối, chạy lại lệnh khởi động Flask trong cửa sổ đang ở thư mục `finance`.

## 5. Dừng và chạy lại

Nhấn **Ctrl+C** trong từng cửa sổ PowerShell để dừng dịch vụ. Khi cần chạy lại, mở ba cửa sổ tại thư mục gốc và làm theo mục 3.

Nếu PowerShell báo cổng đã được sử dụng, kiểm tra ứng dụng đang giữ cổng và đóng phiên chạy cũ nếu đó là dịch vụ của đề tài.

```powershell
netstat -ano -p tcp | Select-String ':(5000|5001|5002)\s+\S+\s+LISTENING'
```

Nếu Portal báo không kết nối được với Academic hoặc Finance, kiểm tra cửa sổ dịch vụ tương ứng rồi tải lại trang sau khi khởi động dịch vụ.

## 6. Kiểm thử tự động

Từ một cửa sổ PowerShell mới tại thư mục gốc, chạy:

```powershell
cd ./portal
./.venv/Scripts/python.exe -m unittest discover -s tests -v
```

Kết quả mong đợi là 12 bài kiểm thử và dòng cuối `OK`.
