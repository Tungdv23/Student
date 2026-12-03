from contextlib import closing
from pathlib import Path
import sqlite3

from flask import Flask, jsonify
from flask.json.provider import DefaultJSONProvider


DATABASE = Path(__file__).with_name("academic.sqlite3")
STUDENTS = (
    (1, "Nguyễn Minh Anh", "Công nghệ thông tin"),
    (2, "Trần Hoàng Bảo", "Hệ thống thông tin"),
    (3, "Lê Ngọc Chi", "Khoa học máy tính"),
    (4, "Phạm Tuấn Dũng", "Kỹ thuật phần mềm"),
    (5, "Hoàng Thu Hà", "Công nghệ thông tin"),
    (6, "Vũ Gia Huy", "Hệ thống thông tin"),
    (7, "Đặng Phương Linh", "Khoa học máy tính"),
    (8, "Bùi Đức Minh", "Kỹ thuật phần mềm"),
    (9, "Đỗ Khánh Ngân", "Công nghệ thông tin"),
    (10, "Ngô Quang Phúc", "Hệ thống thông tin"),
)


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
            STUDENTS,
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
        return jsonify([dict(row) for row in rows])

    @app.get("/api/students/<student_id>")
    def get_student(student_id):
        digits = student_id.lstrip("0")
        if (
            not digits
            or not digits.isascii()
            or not digits.isdecimal()
            or len(digits) > 19
            or int(digits) > 2**63 - 1
        ):
            return jsonify(error="student_id phải là số nguyên dương hợp lệ."), 400

        with closing(sqlite3.connect(database_path)) as connection:
            connection.row_factory = sqlite3.Row
            row = connection.execute(
                "SELECT student_id, full_name, major FROM students WHERE student_id = ?",
                (int(digits),),
            ).fetchone()

        if row is None:
            return jsonify(error="Không tìm thấy sinh viên."), 404
        return jsonify(dict(row))

    @app.errorhandler(404)
    def route_not_found(_error):
        return jsonify(error="Không tìm thấy đường dẫn."), 404

    return app


if __name__ == "__main__":
    create_app().run(port=5001)
