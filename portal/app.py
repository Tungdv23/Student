import json
import re
import unicodedata

from flask import Flask, render_template, request

import config
from api_client import ApiError, get_students, get_tuition


def search_key(value):
    decomposed = unicodedata.normalize("NFD", value.casefold().replace("đ", "d"))
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def load_mapping(path):
    try:
        mapping = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as exc:
        raise ApiError("Không đọc được bảng ánh xạ mã sinh viên.") from exc
    if not isinstance(mapping, dict):
        raise ApiError("Bảng ánh xạ mã sinh viên phải là một đối tượng JSON.")
    return mapping


def finance_code(mapping, student_id):
    code = mapping.get(str(student_id))
    if (
        isinstance(code, str)
        and re.fullmatch(r"[A-Za-z0-9]{10}", code)
        and list(mapping.values()).count(code) == 1
    ):
        return code
    return None


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(config)
    if test_config:
        app.config.update(test_config)

    @app.template_filter("vnd")
    def vnd(amount):
        return f"{amount:,}".replace(",", ".") + " VNĐ"

    @app.get("/")
    def index():
        query = request.args.get("q", "").strip()
        try:
            students = get_students(app.config["ACADEMIC_API_URL"], app.config["API_TIMEOUT"])
        except ApiError as exc:
            return render_template("index.html", query=query, error=str(exc)), exc.status

        try:
            mapping = {} if app.config["DEMO_MODE"] else load_mapping(app.config["STUDENT_MAPPING_FILE"])
            mapping_error = None
        except ApiError as exc:
            mapping, mapping_error = {}, str(exc)
        needle = search_key(query)
        rows = []
        for student in students:
            academic_id = student["academic_id"]
            code = finance_code(mapping, academic_id) if str(academic_id) in mapping else student["student_id"]
            if any(needle in search_key(value) for value in (
                student["full_name"], str(academic_id), code or "",
            )):
                rows.append({**student, "code": code})
        return render_template("index.html", query=query, rows=rows, mapping_error=mapping_error)

    @app.get("/students/<student_id>")
    def student_detail(student_id):
        digits = student_id.lstrip("0")
        try:
            if not re.fullmatch(r"[0-9]{1,19}", digits) or int(digits) > 2**63 - 1:
                raise ApiError("Mã học tập phải là số nguyên dương hợp lệ.", 400)
            student = get_students(
                app.config["ACADEMIC_API_URL"], app.config["API_TIMEOUT"], int(digits)
            )
        except ApiError as exc:
            return render_template("student_detail.html", error=str(exc)), exc.status

        tuition = code = finance_error = None
        try:
            mapping = {} if app.config["DEMO_MODE"] else load_mapping(app.config["STUDENT_MAPPING_FILE"])
            academic_id = student["academic_id"]
            code = finance_code(mapping, academic_id) if str(academic_id) in mapping else student["student_id"]
            if code is None:
                message = "Chưa có ánh xạ mã sinh viên được xác nhận."
                if str(academic_id) in mapping:
                    message = "Mã sinh viên trong bảng ánh xạ sai định dạng hoặc bị trùng."
                raise ApiError(message)
            tuition = get_tuition(app.config["FINANCE_API_URL"], app.config["API_TIMEOUT"], code)
        except ApiError as exc:
            finance_error = str(exc)

        return render_template(
            "student_detail.html", student=student, code=code,
            tuition=tuition, finance_error=finance_error,
        )

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)
