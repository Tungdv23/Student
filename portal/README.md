# Student Portal

Portal Flask chạy tại `http://127.0.0.1:5000`. Trang chủ lấy danh sách từ Academic API, tìm theo họ tên có dấu hoặc không dấu, ID học tập hoặc mã sinh viên đã xác nhận. Trang chi tiết hiển thị hồ sơ và học phí khi có ánh xạ hợp lệ.

## Cài đặt và khởi chạy trên Windows

Yêu cầu Python 3.11 trở lên. Mở PowerShell tại thư mục gốc repo `Student-GitHub` và tạo môi trường dùng chung cho ba dịch vụ.

```powershell
python -m venv .\portal\.venv
.\portal\.venv\Scripts\python.exe -m pip install -r .\portal\requirements.txt
```

Mở ba terminal riêng tại gốc repo và giữ cả ba chạy trong lúc demo.

**Terminal 1 — Academic API, cổng 5001**

```powershell
.\portal\.venv\Scripts\python.exe .\StudentIntegration\academic\app.py
```

Academic API tự khởi tạo SQLite cục bộ khi chạy lần đầu.

**Terminal 2 — Finance API, cổng 5002**

```powershell
cd .\finance
..\portal\.venv\Scripts\python.exe create_database.py
..\portal\.venv\Scripts\python.exe -m flask --app finance_sever run --port 5002
```

Tên mô-đun trong repo là `finance_sever`. Lệnh nạp seed thêm các mã còn thiếu và giữ các bản ghi đã có. Finance đọc cơ sở dữ liệu tại `finance/database/finance.db`.

**Terminal 3 — Student Portal, cổng 5000**

```powershell
.\portal\.venv\Scripts\python.exe .\portal\app.py
```

Mở `http://127.0.0.1:5000`. Nếu API dùng địa chỉ khác, đặt biến môi trường trong terminal của Portal trước khi chạy.

```powershell
$env:ACADEMIC_API_URL = "http://127.0.0.1:5001"
$env:FINANCE_API_URL = "http://127.0.0.1:5002"
```

## Chạy với dữ liệu demo

Giữ Academic API chạy tại cổng 5001. Mã sinh viên nằm trong từng dòng của `STUDENTS` tại `StudentIntegration/academic/app.py`. Finance thông thường và Finance demo nạp cùng seed từ `finance/database/init.sql`. Portal lấy `student_id` từ Academic và gửi trực tiếp sang Finance demo. Finance demo chạy ở cổng 5003, dùng SQLite tạm. Finance thông thường vẫn dùng cổng 5002.

Mở terminal tại gốc repo để chạy Finance demo:

```powershell
python ./portal/demo_finance.py
```

Dừng Portal đang chạy, rồi mở lại trong một terminal tại gốc repo:

```powershell
$env:PORTAL_DEMO = "1"
python ./portal/app.py
```

Nếu dùng môi trường ảo, thay `python` bằng `./portal/.venv/Scripts/python.exe` trong hai lệnh trên.

| Trang | Ca demo |
| --- | --- |
| `/students/1` | Nguyễn Minh Anh, mã `B24DCCC281`, đã đóng đủ 20.000.000 VNĐ. |
| `/students/2` | Mã `B24DCCC282`, còn phải đóng 2.000.000 VNĐ. |
| `/students/8` | Mã `B24DCCC288`, còn phải đóng 17.700.000 VNĐ. |
| `/students/9` | Mã `B24DCCC289`, còn phải đóng 8.000.000 VNĐ. |
| `/students/10` | Mã `B24DCCC290`, chưa đóng học phí, còn phải đóng 19.000.000 VNĐ. |

Tìm `B24DCCC282` ở trang chủ để demo tìm theo mã. Dừng Finance demo và tải lại hồ sơ ID 1 để demo mất kết nối. Để quay về chế độ thông thường, dừng Portal rồi chạy lại từ terminal mới, hoặc đặt `$env:PORTAL_DEMO = "0"` trước khi chạy.

## Ánh xạ bổ sung do nhóm trưởng xác nhận

Đề nghị nhóm trưởng đối chiếu từ danh sách sinh viên có mã định danh chính thức và xác nhận bảng theo mẫu dưới đây. Hậu tố của mã Finance và thứ tự bản ghi Academic không xác định danh tính.

| ID học tập | Họ tên để đối chiếu | Mã Finance đã xác nhận | Nguồn đối chiếu |
| --- | --- | --- | --- |
| 1–10, ghi riêng từng sinh viên | Lấy từ Academic API | Chờ nhóm trưởng cung cấp | Chờ nhóm trưởng xác nhận |

Sau khi được xác nhận, tạo `portal/student_mapping.json` với khóa là `academic_id` dạng chuỗi và giá trị là mã Finance đúng như API lưu. Có thể bắt đầu bằng đối tượng JSON rỗng `{}`. Mã Finance gồm đúng 10 ký tự chữ hoặc số ASCII, phân biệt chữ hoa và chữ thường trong truy vấn SQLite. Mỗi mã chỉ thuộc về một ID. Git bỏ qua tệp ánh xạ cục bộ.

Với hồ sơ có mã dùng chung trong Academic, Portal tra học phí trực tiếp bằng mã đó. Khi Academic chưa có mã và bảng bổ sung cũng trống, danh sách dùng ID học tập. Trang chi tiết báo chưa có ánh xạ và bỏ qua truy vấn học phí cho sinh viên đó.

## Demo và kiểm thử

1. Mở trang chủ, nhập `nguyen minh anh`, bấm **Tìm kiếm**, rồi chọn **Xem chi tiết**.
2. Quan sát mã sinh viên, số tiền và trạng thái học phí. Mở hồ sơ ID 8 để xem trường hợp đã đóng một phần học phí.
3. Dùng nút **Quay lại danh sách**. Mở `/students/999` để demo hồ sơ không tồn tại.
4. Dừng Finance bằng Ctrl+C khi đang có một hồ sơ đã ánh xạ, rồi tải lại trang chi tiết. Portal vẫn hiển thị học tập và báo mất kết nối Finance.
5. Khởi động lại Finance, dừng Academic và tải lại trang chủ để demo thông báo mất kết nối Academic.

Chạy bộ kiểm thử tự động bằng PowerShell từ gốc repo.

```powershell
cd .\portal
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Kiểm tra, commit và push

Từ thư mục gốc repo trên nhánh `feature/portal`, kiểm tra danh sách staged trước khi tự commit và push.

```powershell
git status --short --branch
git diff --cached --stat
git diff --cached --check
git diff --cached
git commit -m "Build Student Portal and integrate student APIs"
git push -u origin feature/portal
```
