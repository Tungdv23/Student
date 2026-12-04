# Báo cáo phần Academic API

## Mục tiêu và phạm vi

Trong đề tài 04 môn Nhập môn Tích hợp hệ thống, Academic API là dịch vụ REST cung cấp dữ liệu sinh viên để Portal tra cứu danh sách và hồ sơ cá nhân. Dịch vụ triển khai bằng Python Flask, sử dụng SQLite và chạy trên cổng 5001.

## Thiết kế dữ liệu và xử lý yêu cầu

Bảng `students` có ba cột. `student_id` là khóa chính kiểu `INTEGER`. `full_name` và `major` là hai trường `TEXT NOT NULL`. Trong lần khởi động đầu tiên, ứng dụng tạo tệp `academic.sqlite3` và thêm 10 sinh viên giả lập. Khi ứng dụng khởi động lại, thao tác chèn bỏ qua các ID đã tồn tại nên dữ liệu mẫu không bị nhân đôi.

Khi nhận `GET /api/students`, Flask đọc các bản ghi từ SQLite, sắp xếp theo ID tăng dần và trả một mảng JSON. Khi nhận `GET /api/students/<student_id>`, Flask kiểm tra ID trước khi truy vấn và truyền ID bằng tham số SQLite. Phản hồi `200` chứa đối tượng sinh viên khi tìm thấy bản ghi. Phản hồi `400` cho biết ID không hợp lệ và phản hồi `404` cho biết ID hợp lệ nhưng chưa có bản ghi. Phản hồi lỗi dùng trường `error`.

Luồng tra cứu dự kiến khi tích hợp là Portal gửi yêu cầu GET đến Flask, Flask đọc SQLite, sau đó Portal nhận JSON và hiển thị kết quả theo mã HTTP.

## Kết quả kiểm thử

Máy chủ đã được kiểm tra qua HTTP trên cổng 5001. Kiểm thử lại bằng Flask test client với một tệp SQLite mới xác nhận các kết quả sau.

| Ca kiểm thử | Kết quả |
| --- | --- |
| Khởi tạo SQLite hai lần | Bảng có đúng 10 bản ghi |
| `GET /api/students` | `200`, mảng 10 sinh viên với ID từ 1 đến 10 |
| `GET /api/students/1` | `200`, hồ sơ Nguyễn Minh Anh giữ nguyên dấu tiếng Việt |
| `GET /api/students/abc` | `400`, đối tượng JSON có thông báo ID không hợp lệ |
| `GET /api/students/999` | `404`, đối tượng JSON có thông báo không tìm thấy sinh viên |

Khi demo trên Postman, có thể chụp vùng hiển thị URL, mã HTTP và JSON cho bốn yêu cầu GET trên. Ảnh có thể đưa vào mục kiểm thử của báo cáo nhóm sau khi thực hiện.

## Kết luận

Academic API đáp ứng các yêu cầu đã nêu cho phần Academic của đề tài 04, gồm Flask, SQLite với 10 sinh viên giả lập, hai endpoint GET, JSON, mã lỗi 400 và 404, và cổng 5001. Hợp đồng API và quy trình chạy thử nằm trong README để người phụ trách Portal sử dụng khi tích hợp.

Cập nhật CV3. Academic bổ sung `academic_id` dạng số và trả `student_id` là mã chung dạng chuỗi cho cả 10 hồ sơ seed. Finance có bản ghi học phí cho cả 10 mã seed. SQLite tiếp tục lưu khóa chính dạng số.
