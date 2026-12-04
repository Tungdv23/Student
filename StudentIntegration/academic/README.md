# Hướng dẫn bàn giao Academic API

Academic API cung cấp danh sách và hồ sơ sinh viên cho người phụ trách Portal của đề tài 04.

## Khởi động trên Windows

Mở PowerShell tại thư mục `StudentIntegration` và chạy:

```powershell
cd .\academic
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Giữ terminal chạy Flask trong lúc demo. Địa chỉ API trên cùng máy là `http://127.0.0.1:5001`. Tệp `academic.sqlite3` được tạo cạnh `app.py` và có sẵn 10 sinh viên giả lập với ID từ 1 đến 10 khi khởi tạo trên cơ sở dữ liệu mới.

## Hợp đồng API

### Mã sinh viên dùng chung với Finance demo

Academic trả `academic_id` dạng số và `student_id` dạng chuỗi hoặc `null` khi chưa có mã. Hai đường dẫn `/api/students/1` và `/api/students/B24DCCC281` mở cùng hồ sơ seed. Finance dùng các mã seed tương ứng trong `finance/database/init.sql`. Finance có bản ghi học phí cho cả 10 mã seed. Cột khóa chính trong SQLite hiện có vẫn dùng số nguyên.


Các lệnh GET dưới đây không cần body hoặc thông tin xác thực. Phản hồi có kiểu `application/json`.

| Endpoint | Mã HTTP | Nội dung |
| --- | --- | --- |
| `GET /api/students` | 200 | Mảng đối tượng sinh viên, sắp xếp theo ID tăng dần |
| `GET /api/students/<student_id>` | 200 | Đối tượng sinh viên tương ứng |
| `GET /api/students/<student_id>` | 400 | `{"error":"ID học tập hoặc mã sinh viên không hợp lệ."}` |
| `GET /api/students/<student_id>` | 404 | `{"error":"Không tìm thấy sinh viên."}` |

ID học tập hợp lệ gồm các chữ số ASCII và có giá trị từ 1 đến 9223372036854775807. API chấp nhận số 0 ở đầu, ví dụ `001` tương ứng với `1`. Đường dẫn không tồn tại trả `404` với trường `error` và thông báo `Không tìm thấy đường dẫn.`

Ví dụ phản hồi của `GET /api/students/1`:

```json
{
  "student_id": "B24DCCC281",
  "academic_id": 1,
  "full_name": "Nguyễn Minh Anh",
  "major": "Công nghệ thông tin"
}
```

Khi hiển thị danh sách, Portal dùng `full_name` và `major`, đồng thời giữ `academic_id` để gọi endpoint chi tiết khi chọn một sinh viên. Kiểm tra mã HTTP trước khi đọc dữ liệu sinh viên. Với `400` hoặc `404`, có thể hiển thị nội dung trường `error`.

Trong buổi demo trên cùng máy, backend của Portal có thể gọi địa chỉ loopback ở trên. Nếu mã JavaScript của Portal gọi trực tiếp từ một origin khác, ứng dụng hiện tại chưa cung cấp header CORS. Hai bên có thể dùng backend Portal làm trung gian hoặc thống nhất cấu hình CORS khi tích hợp. Nếu chạy trên hai máy, hai bên cần thống nhất địa chỉ mạng và cấu hình lắng nghe vì `127.0.0.1` chỉ trỏ đến máy đang thực hiện yêu cầu.

## Kiểm thử bằng Postman

1. Giữ Flask chạy và mở Postman Desktop trên cùng máy.
2. Tạo một HTTP request, chọn `GET`, nhập URL ở bảng dưới và giữ Body trống.
3. Nhấn **Send**. Xem mã trạng thái ở vùng phản hồi và nội dung JSON trong tab **Body**. Lặp lại cho từng URL.

| URL | Kết quả mong đợi |
| --- | --- |
| `http://127.0.0.1:5001/api/students` | `200 OK`, mảng gồm 10 đối tượng |
| `http://127.0.0.1:5001/api/students/1` | `200 OK`, đối tượng có `academic_id` bằng 1 và `student_id` bằng `B24DCCC281` và tên đúng dấu |
| `http://127.0.0.1:5001/api/students/abc` | `400 Bad Request`, JSON có trường `error` báo ID sai định dạng |
| `http://127.0.0.1:5001/api/students/999` | `404 Not Found`, JSON có trường `error` báo thiếu bản ghi |

Để Postman tự chấm, mở **Scripts → Post-response** của request danh sách và dán đoạn sau. Nhấn **Send** rồi mở **Test Results**. [Tài liệu kiểm thử của Postman](https://learning.postman.com/docs/tests-and-scripts/write-scripts/test-scripts/)

```javascript
pm.test("HTTP 200 và có 10 sinh viên", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").with.lengthOf(10);
});
```

Với mỗi request lỗi, dùng đoạn dưới. Giữ `400` cho URL `abc` và đổi thành `404` cho URL `999`.

```javascript
pm.test("HTTP 400 và có thông báo lỗi", function () {
    pm.response.to.have.status(400);
    pm.expect(pm.response.json().error).to.be.a("string");
});
```

## Đưa mã nguồn lên GitHub

### Kho chung đã tồn tại

Clone kho của nhóm hoặc mở bản clone hiện có. Từ thư mục gốc của kho, bảo đảm thư mục `academic` chứa năm tệp chỉ định trong lệnh bên dưới. Kiểm tra nhánh gốc và trạng thái Git trước khi tạo nhánh. Chạy các lệnh sau từ một bản làm việc sạch, cập nhật theo nhánh gốc của nhóm.

```powershell
git status
git switch -c academic-api
git add -- academic/app.py academic/requirements.txt academic/.gitignore academic/README.md academic/BAO_CAO_ACADEMIC.md
git diff --cached --name-only
git commit -m "Add Academic API and handoff documentation"
git push -u origin academic-api
```

Kiểm tra danh sách staged trước khi commit. Nếu gốc kho chứa thư mục `StudentIntegration`, thêm tiền tố `StudentIntegration/` trước từng đường dẫn `academic/` trong lệnh `git add`. Sau khi push, mở pull request từ nhánh `academic-api` vào nhánh gốc của nhóm.

### Kho GitHub mới

Nếu nhóm chưa có kho, tạo một repository GitHub trống, chưa khởi tạo README, license hay .gitignore. Mở PowerShell tại `C:\Máu\Student\StudentIntegration`. Thay `OWNER` và `REPOSITORY` bằng tên tài khoản hoặc tổ chức và tên kho thực tế. Đăng nhập GitHub khi Git yêu cầu. [Tài liệu đưa mã nguồn cục bộ lên GitHub](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github?platform=windows)

```powershell
git init -b main
git add -- academic/app.py academic/requirements.txt academic/.gitignore academic/README.md academic/BAO_CAO_ACADEMIC.md
git diff --cached --name-only
git commit -m "Add Academic API and handoff documentation"
git remote add origin https://github.com/OWNER/REPOSITORY.git
git remote -v
git push -u origin main
```

`academic/.gitignore` loại khỏi Git các tệp sinh ra khi chạy như `academic.sqlite3`, `__pycache__` và `.venv`. Thành viên nhận mã chạy lại lệnh khởi động để tạo SQLite trên máy mình.
