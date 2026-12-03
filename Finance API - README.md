1. Giới thiệu.
Finance API: Cung cấp thông tin học phí của sinh viên.

Công nghệ sử dụng:
Python
Flask
SQLite
REST API

2. Kiến trúc hệ thống
Thành phần: Finance API
Địa chỉ: http://127.0.0.1:5002
Chức năng: Thông tin học phí

3. Cấu trúc thư mục:
StudentIntegration/
│
└── finance/
    │
    ├── app/
    │   ├── __pycache__/
    │   │
    │   ├── database.py
    │   ├── routes.py
    │   └── services.py
    │
    ├── database/
    │   ├── finance.db
    │   └── init.sql
    │
    ├── create_database.py
    ├── finance_sever.py
    ├── test_database.py
    │
    ├── venv/
    │
    ├── .gitignore
    ├── Finance API - README.md
    └── requirements.txt

4. Danh sách API
GET /api/tuition/<student_id> - Lấy thông tin học phí theo mã sinh viên
Dữ liệu trả về:
{
  "student_id": "D24DCCN001",
  "total": 15000000,
  "paid": 10000000,
  "remaining": 5000000
}

5. Kiểm thử hệ thống
Quy ước HTTP Status Code:
200 OK - Tra cứu thành công
400 Bad Request - Mã sinh viên không hợp lệ
404 Not Found - Không tìm thấy dữ liệu

Trường hợp mong đợi:
TC01 - Mã sinh viên hợp lệ - Trả về đầy đủ dữ liệu
TC02 - Mã sinh viên sai định dạng - Trả về 400
TC03 - Mã sinh viên không tồn tại - Trả về 404

Kết quả:
TC01: Thành công
TC02: Thành công
TC03: Thành công

6. Khởi chạy
cd finance
python finance_server.py

7. Luồng
finance_sever.py → routes.py → services.py → database.py → finance.db.

Portal / Client - Gửi yêu cầu tra cứu học phí qua HTTP GET
finance_sever.py - Khởi chạy Flask Server và đăng ký Blueprint
routes.py - Nhận request, kiểm tra mã sinh viên và điều hướng xử lý
services.py - Xử lý nghiệp vụ, tính học phí còn phải đóng
database.py - Thực hiện truy vấn dữ liệu SQLite
database/finance.db - Lưu trữ thông tin học phí sinh viên
->Trả kết quả JSON về Portal / Client

7. Quản lý mã nguồn
feature/finance: Phát triển Finance API.

8. Thành viên thực hiện
Thành viên 2 - Phạm Hoàng Ngân (D24CQCC214)

9. Ghi chú
Dữ liệu sử dụng trong dự án là dữ liệu giả lập phục vụ mục đích học tập.
Các server được triển khai trên môi trường local.

