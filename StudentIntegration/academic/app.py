from contextlib import closing
from pathlib import Path
import re
import sqlite3

from flask import Flask, jsonify
from flask.json.provider import DefaultJSONProvider


DATABASE = Path(__file__).with_name("academic.sqlite3")
# Each seed is (student_id, academic_id, full_name, major).
STUDENTS = (
    ("B24DCCC281", 1, "Nguyễn Minh Anh", "Công nghệ thông tin"),
    ("B24DCCC282", 2, "Trần Hoàng Bảo", "Hệ thống thông tin"),
    ("B24DCCC283", 3, "Lê Ngọc Chi", "Khoa học máy tính"),
    ("B24DCCC284", 4, "Phạm Tuấn Dũng", "Kỹ thuật phần mềm"),
    ("B24DCCC285", 5, "Hoàng Thu Hà", "Công nghệ thông tin"),
    ("B24DCCC286", 6, "Vũ Gia Huy", "Hệ thống thông tin"),
    ("B24DCCC287", 7, "Đặng Phương Linh", "Khoa học máy tính"),
    ("B24DCCC288", 8, "Bùi Đức Minh", "Kỹ thuật phần mềm"),
    ("B24DCCC289", 9, "Đỗ Khánh Ngân", "Công nghệ thông tin"),
    ("B24DCCC290", 10, "Ngô Quang Phúc", "Hệ thống thông tin"),
)

ACADEMIC_IDS_BY_CODE = {code: academic_id for code, academic_id, _, _ in STUDENTS}
SEED_IDS_BY_STUDENT = {(academic_id, name): code for code, academic_id, name, _ in STUDENTS}


def student_payload(row):
    academic_id = row["student_id"]
    return {
        "student_id": SEED_IDS_BY_STUDENT.get((academic_id, row["full_name"])),
        "academic_id": academic_id,
        "full_name": row["full_name"],
        "major": row["major"],
    }


def init_db(database_path):
    with closing(sqlite3.connect(database_path)) as connection, connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY,
                full_name TEXT NOT NULL,
                major TEXT NOT NULL
            )
            """
        )
        connection.executemany(
            """
            INSERT INTO students (student_id, full_name, major) VALUES (?, ?, ?)
            ON CONFLICT(student_id) DO NOTHING
            """,
            ((academic_id, name, major) for _, academic_id, name, major in STUDENTS),
        )


def create_app(database_path=DATABASE):
    app = Flask(__name__)
    if isinstance(app.json, DefaultJSONProvider):
        app.json.ensure_ascii = False
    init_db(database_path)

    @app.get("/api/students")
    def list_students():
        with closing(sqlite3.connect(database_path)) as connection:
            connection.row_factory = sqlite3.Row
            rows = connection.execute(
                "SELECT student_id, full_name, major FROM students ORDER BY student_id"
            ).fetchall()
        return jsonify([student_payload(row) for row in rows])

    @app.get("/api/students/<student_id>")
    def get_student(student_id):
        is_code = re.fullmatch(r"[A-Z0-9]{10}", student_id) and not student_id.isdecimal()
        if is_code:
            academic_id = ACADEMIC_IDS_BY_CODE.get(student_id)
        else:
            digits = student_id.lstrip("0")
            if not re.fullmatch(r"[0-9]{1,19}", digits) or int(digits) > 2**63 - 1:
                return jsonify(error="ID học tập hoặc mã sinh viên không hợp lệ."), 400
            academic_id = int(digits)

        with closing(sqlite3.connect(database_path)) as connection:
            connection.row_factory = sqlite3.Row
            row = connection.execute(
                "SELECT student_id, full_name, major FROM students WHERE student_id = ?",
                (academic_id,),
            ).fetchone()

        if row is None:
            return jsonify(error="Không tìm thấy sinh viên."), 404
        student = student_payload(row)
        if is_code and student["student_id"] != student_id:
            return jsonify(error="Không tìm thấy sinh viên."), 404
        return jsonify(student)

    @app.errorhandler(404)
    def route_not_found(_error):
        return jsonify(error="Không tìm thấy đường dẫn."), 404

    return app


if __name__ == "__main__":
    create_app().run(port=5001)
