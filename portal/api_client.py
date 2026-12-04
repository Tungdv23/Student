import re

import requests


class ApiError(Exception):
    def __init__(self, message, status=502):
        super().__init__(message)
        self.status = status


def get_json(base_url, path, service, timeout, *, not_found, invalid_id):
    try:
        response = requests.get(
            f"{base_url.rstrip('/')}{path}", timeout=timeout, allow_redirects=False
        )
    except requests.Timeout as exc:
        raise ApiError(f"{service} phản hồi quá thời gian chờ.", 504) from exc
    except requests.RequestException as exc:
        raise ApiError(f"Không kết nối được với {service}.", 503) from exc

    if response.status_code == 400:
        raise ApiError(invalid_id, 400)
    if response.status_code == 404:
        raise ApiError(not_found, 404)
    if response.status_code != 200:
        raise ApiError(f"{service} trả về lỗi HTTP {response.status_code}.")

    try:
        return response.json()
    except ValueError as exc:
        raise ApiError(f"{service} trả về dữ liệu không hợp lệ.") from exc


def is_student(data):
    return (
        isinstance(data, dict)
        and type(data.get("academic_id", data.get("student_id"))) is int
        and 0 < data.get("academic_id", data.get("student_id")) <= 2**63 - 1
        and (
            "academic_id" not in data
            or ("student_id" in data and data["student_id"] is None)
            or (
                isinstance(data.get("student_id"), str)
                and re.fullmatch(r"[A-Za-z0-9]{10}", data["student_id"])
            )
        )
        and all(
            isinstance(data.get(field), str) and data[field].strip()
            for field in ("full_name", "major")
        )
    )


def get_students(base_url, timeout, student_id=None):
    path = "/api/students"
    if student_id is not None:
        path += f"/{student_id}"
    data = get_json(
        base_url, path, "Academic API", timeout,
        not_found="Không tìm thấy sinh viên." if student_id else "Không tìm thấy danh sách sinh viên.",
        invalid_id="Academic API từ chối mã học tập.",
    )
    if student_id is None:
        valid = isinstance(data, list) and all(map(is_student, data))
    else:
        valid = is_student(data) and data.get("academic_id", data["student_id"]) == student_id
    if not valid:
        raise ApiError("Academic API trả về dữ liệu sinh viên không hợp lệ.")
    if student_id is None:
        return [normalize_student(student) for student in data]
    return normalize_student(data)


def normalize_student(student):
    if "academic_id" in student:
        return student
    return {**student, "academic_id": student["student_id"], "student_id": None}


def get_tuition(base_url, timeout, code):
    data = get_json(
        base_url, f"/api/tuition/{code}", "Finance API", timeout,
        not_found="Không tìm thấy thông tin học phí.",
        invalid_id="Finance API từ chối mã sinh viên đã ánh xạ.",
    )
    if (
        not isinstance(data, dict)
        or data.get("student_id") != code
        or any(type(data.get(key)) is not int for key in ("total", "paid", "remaining"))
        or not 0 <= data["paid"] <= data["total"]
        or data["remaining"] != data["total"] - data["paid"]
    ):
        raise ApiError("Finance API trả về dữ liệu học phí không khớp hoặc không hợp lệ.")
    return data
