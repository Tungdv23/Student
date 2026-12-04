# Báo cáo CV3 — Student Portal và tích hợp hệ thống

## Kiến trúc

```mermaid
flowchart LR
    B["Trình duyệt"] <-->|HTTP và HTML| P["Student Portal · Flask :5000"]
    P <-->|REST JSON · danh sách và hồ sơ| A["Academic API :5001"]
    P <-->|REST JSON · học phí theo mã đã xác nhận| F["Finance API :5002"]
    M["Bảng ánh xạ cục bộ"] --> P
```

Flask Portal dùng Requests để gọi hai API, kiểm tra JSON rồi đưa dữ liệu vào mẫu Jinja2. Trình duyệt gửi biểu mẫu và nhận HTML. SQLite thuộc hai dịch vụ nguồn. Portal chỉ gọi các endpoint HTTP.

- **Trang chủ.** `GET /` gọi `GET /api/students`. Portal tìm trong danh sách vừa nhận theo tên, ID học tập và mã Finance đã có ánh xạ.
- **Trang chi tiết.** `GET /students/<id>` kiểm tra ID rồi gọi `GET /api/students/<id>`. Khi Academic có mã dùng chung hoặc bảng ánh xạ bổ sung có mã hợp lệ và duy nhất, Portal gọi `GET /api/tuition/<mã>`. Portal kiểm tra mã phản hồi và số tiền, định dạng VNĐ, rồi xác định đã hoàn thành khi số dư bằng 0.
- **Lỗi tích hợp.** Portal báo lỗi Academic bằng HTML với HTTP 400, 404, 502, 503 hoặc 504 tùy trường hợp. Lỗi Finance chỉ xuất hiện ở phần học phí. Hồ sơ học tập đã tải vẫn hiển thị với HTTP 200. Requests dùng timeout 3 giây cho kết nối và đọc.

## Đối chiếu dữ liệu

Academic trả 10 hồ sơ, với `academic_id` từ 1 đến 10, tên, ngành và mã demo trong `student_id` nếu có. Finance trả số tiền theo mã chuỗi. Qua HTTP, các mã `D24CQCC001` đến `D24CQCC005` đều trả 200. Ví dụ `D24CQCC002` có tổng học phí 20.000.000 VNĐ, đã đóng 18.000.000 VNĐ và còn 2.000.000 VNĐ. Finance trả 400 với mã `1` và 404 với `D24CQCC999`.

Các mã seed dùng chung cho Academic và Finance. Finance thông thường nhận trực tiếp mã seed dùng chung. Bảng đối chiếu cục bộ vẫn hỗ trợ bản ghi cần mã Finance khác. Finance không trả tên để đối chiếu. Mã seed dùng chung được cấu hình trong mã nguồn. Các cặp ngoài seed có thể dùng bảng đối chiếu trong README.

## Kết quả kiểm thử ngày 04/12/2026

Chạy 12 bài tự động bằng Flask test client và mô phỏng phản hồi HTTP. Cả 12 bài đạt. Kiểm tra thêm qua HTTP loopback trên ba cổng với mã Academic và Finance trong checkout. Phiên kiểm tra dùng SQLite được Academic khởi tạo tạm và Finance đọc tệp có sẵn.

| Ca | Kết quả thực tế |
| --- | --- |
| TC01 · Danh sách | HTTP thực tế 200, hiển thị đủ 10 tên từ Academic. |
| TC02 · Tìm theo tên | HTTP thực tế với `nguyen minh anh` tìm được Nguyễn Minh Anh. Kiểm thử tự động cũng xác nhận tìm theo hai dạng mã. |
| TC03 · Chi tiết | HTTP thực tế 200, hiện ngành học của hồ sơ ID 1. |
| TC04 · Kết hợp hai bộ dữ liệu | Đạt bằng hồ sơ và mã giả lập, bao gồm hai trạng thái học phí. Chưa đối chiếu được một hồ sơ chung giữa hai API thật. |
| TC05 · Sinh viên không tồn tại | HTTP thực tế 404 tại `/students/999`. |
| TC06 · Academic dừng | HTTP thực tế 503 và thông báo tiếng Việt sau khi dừng Academic. |
| TC07 · Finance dừng | Kiểm thử mô phỏng mất kết nối đạt, trang chi tiết giữ hồ sơ và trả 200. |
| TC08 · Thiếu học phí | Finance thực tế trả 404 cho mã kiểm tra. Portal xử lý phản hồi 404 giả lập và giữ hồ sơ học tập. |
| TC09 · Timeout | Kiểm thử mô phỏng đạt. Academic trả trang lỗi 504, Finance hiện thông báo trên trang hồ sơ 200. |
| TC10 · Mã không tương ứng | HTTP thực tế hiện thông báo chưa có ánh xạ. Kiểm thử tự động xác nhận bỏ qua gọi Finance khi mã sai hoặc trùng, và từ chối JSON học phí có mã khác. |

Các bài bổ sung kiểm tra ID sai, HTTP 500 và JSON hỏng. Đã kiểm tra phản hồi HTML và CSS qua HTTP. Chưa kiểm tra hiển thị trực quan trên thiết bị di động.

## Tệp bàn giao

| Tệp | Vai trò |
| --- | --- |
| `app.py` | Route, tìm kiếm, đọc ánh xạ và ghép kết quả. |
| `api_client.py` | Gọi REST, kiểm tra HTTP, JSON và hợp đồng dữ liệu. |
| `config.py` | Địa chỉ dịch vụ, timeout và đường dẫn bảng ánh xạ. |
| `templates/base.html` | Khung trang và thanh tiêu đề. |
| `templates/index.html` | Tìm kiếm và danh sách sinh viên. |
| `templates/student_detail.html` | Hồ sơ và học phí trên cùng trang. |
| `static/css/style.css` | Màu sắc, trạng thái học phí và bố cục responsive. |
| `tests/test_portal.py` | Kiểm thử TC01–TC10 và phản hồi lỗi bổ sung. |
| `requirements.txt` | Flask và Requests. |
| `.gitignore` | Loại tệp ánh xạ cục bộ, môi trường ảo và cache Python. |
| `README.md` | Cài đặt, khởi chạy ba server, demo, kiểm thử và thao tác Git. |
| `BAO_CAO_PORTAL.md` | Kiến trúc, kết quả kiểm thử và vấn đề bàn giao. |

## Việc cần nhóm trưởng xử lý

1. Cung cấp nguồn đối chiếu và xác nhận từng cặp ID Academic với mã Finance.
2. Chọn ít nhất một hồ sơ đã xác nhận để chạy lại TC04 qua cả hai API thật. Kiểm tra TC07 và TC08 trên môi trường demo khi có hồ sơ phù hợp.
3. Thống nhất nhánh đích của pull request cho `feature/portal`.

## Kiểm thử bổ sung với seed demo

Khối `STUDENTS` trong `StudentIntegration/academic/app.py` khai báo mã dùng chung cho ID 1–10. `demo_finance.py` chạy logic Finance hiện có trên cổng 5003 với cơ sở dữ liệu tạm, nạp học phí từ `finance/database/init.sql` cho cả 10 mã seed. `PORTAL_DEMO=1` dùng trực tiếp `student_id` do Academic trả về và hiển thị nhãn dữ liệu giả lập.

Trong lần kiểm tra trước khi bổ sung học phí cho ID 8–10, kiểm tra HTTP trên ba tiến trình xác nhận TC04 với dữ liệu seed (ID 1 đã đóng đủ, ID 2 còn 2.000.000 VNĐ), TC07 khi dừng Finance demo, TC08 khi Finance trả 404 cho ID 8 và ca học phí còn thiếu với ID 9–10. Đã kiểm tra thêm tìm theo mã `B24DCCC282`. Bộ 12 bài kiểm thử tự động tiếp tục đạt. Các cặp mã Finance của nhóm vẫn cần đối chiếu riêng.

Lần kiểm tra ban đầu sau khi đồng bộ mã B24DCCC xác nhận qua HTTP ở chế độ thông thường đủ 10 mã Academic, 7 bản ghi Finance, 3 phản hồi Finance 404 và trang Portal hiển thị đúng mã. Đã kiểm tra trực tiếp số tiền của hồ sơ 1–2 và tìm theo mã. Cả 12 bài tự động đạt.

Lần kiểm tra sau khi bổ sung ba bản ghi cuối xác nhận Finance ở cổng 5002 và Portal ở cổng 5000 hiển thị số tiền còn phải đóng của ID 8–10 lần lượt là 17.700.000, 8.000.000 và 19.000.000 VNĐ. Cả 12 bài kiểm thử tự động đều đạt.
