import json
import unittest
from unittest.mock import Mock, patch

import requests

from app import create_app


STUDENT = {"student_id": 1, "full_name": "Sinh Viên Kiểm Thử", "major": "Ngành mẫu"}
CODE = "TEST000001"


def response(data=None, status=200):
    return Mock(status_code=status, json=Mock(return_value=data))


class PortalTests(unittest.TestCase):
    def setUp(self):
        self.mapping = Mock()
        self.mapping.read_text.side_effect = FileNotFoundError()
        app = create_app()
        app.config.update(TESTING=True, DEMO_MODE=False, STUDENT_MAPPING_FILE=self.mapping)
        self.client = app.test_client()
        self.http = self.enterContext(patch("api_client.requests.get"))

    def set_mapping(self, mapping=None):
        self.mapping.read_text.side_effect = None
        self.mapping.read_text.return_value = json.dumps(mapping or {"1": CODE})

    def test_tc01_list(self):
        self.http.return_value = response([STUDENT])
        result = self.client.get("/")
        self.assertEqual(result.status_code, 200)
        self.assertIn(STUDENT["full_name"], result.text)
        self.http.assert_called_once()
        self.assertTrue(self.http.call_args.args[0].endswith("/api/students"))

    def test_tc02_search(self):
        other = {**STUDENT, "student_id": 2, "full_name": "Tên Khác"}
        self.http.return_value = response([STUDENT, other])
        self.set_mapping()
        for query in ("sinh vien", "test000001", "1"):
            with self.subTest(query=query):
                result = self.client.get("/", query_string={"q": query})
                self.assertIn(STUDENT["full_name"], result.text)
                self.assertNotIn(other["full_name"], result.text)

    def test_tc03_detail(self):
        self.http.return_value = response(STUDENT)
        result = self.client.get("/students/001")
        self.assertEqual(result.status_code, 200)
        self.assertIn(STUDENT["major"], result.text)
        self.http.assert_called_once()
        self.assertTrue(self.http.call_args.args[0].endswith("/api/students/1"))

    def test_tc04_combined_synthetic_records(self):
        self.set_mapping()
        for paid, label in (
            (15000000, "Đã hoàn thành học phí"),
            (10000000, "Chưa hoàn thành học phí"),
        ):
            with self.subTest(paid=paid):
                self.http.side_effect = [response(STUDENT), response({
                    "student_id": CODE, "total": 15000000,
                    "paid": paid, "remaining": 15000000 - paid,
                })]
                result = self.client.get("/students/1")
                self.assertEqual(result.status_code, 200)
                self.assertIn(STUDENT["full_name"], result.text)
                self.assertIn("15.000.000 VNĐ", result.text)
                self.assertIn(label, result.text)
                self.assertTrue(self.http.call_args.args[0].endswith(f"/api/tuition/{CODE}"))

    def test_tc05_student_not_found(self):
        self.http.return_value = response(status=404)
        result = self.client.get("/students/999")
        self.assertEqual(result.status_code, 404)
        self.assertIn("Không tìm thấy sinh viên", result.text)

    def test_tc06_academic_connection_error(self):
        self.http.side_effect = requests.ConnectionError()
        result = self.client.get("/")
        self.assertEqual(result.status_code, 503)
        self.assertIn("Không kết nối được với Academic API", result.text)

    def test_tc07_finance_connection_error(self):
        self.set_mapping()
        self.http.side_effect = [response(STUDENT), requests.ConnectionError()]
        result = self.client.get("/students/1")
        self.assertEqual(result.status_code, 200)
        self.assertIn(STUDENT["full_name"], result.text)
        self.assertIn("Không kết nối được với Finance API", result.text)

    def test_tc08_tuition_not_found(self):
        self.set_mapping()
        self.http.side_effect = [response(STUDENT), response(status=404)]
        result = self.client.get("/students/1")
        self.assertEqual(result.status_code, 200)
        self.assertIn("Không tìm thấy thông tin học phí", result.text)

    def test_tc09_timeout(self):
        self.http.side_effect = requests.Timeout()
        result = self.client.get("/")
        self.assertEqual(result.status_code, 504)
        self.assertIn("quá thời gian chờ", result.text)
        self.set_mapping()
        self.http.side_effect = [response(STUDENT), requests.Timeout()]
        result = self.client.get("/students/1")
        self.assertEqual(result.status_code, 200)
        self.assertIn("Finance API phản hồi quá thời gian chờ", result.text)

    def test_tc10_missing_or_invalid_mapping(self):
        self.http.return_value = response(STUDENT)
        self.assertIn("Chưa có ánh xạ", self.client.get("/students/1").text)
        self.set_mapping({"1": "1"})
        self.assertIn("sai định dạng", self.client.get("/students/1").text)
        self.set_mapping({"1": CODE, "2": CODE})
        self.assertIn("bị trùng", self.client.get("/students/1").text)
        self.assertEqual(self.http.call_count, 3)

    def test_invalid_request_and_invalid_upstream_data(self):
        self.assertEqual(self.client.get("/students/abc").status_code, 400)
        self.http.assert_not_called()
        self.http.return_value = response([{"student_id": True}])
        self.assertEqual(self.client.get("/").status_code, 502)
        self.http.return_value = response()
        self.http.return_value.json.side_effect = ValueError()
        self.assertEqual(self.client.get("/").status_code, 502)
        self.http.return_value = response(status=500)
        self.assertIn("HTTP 500", self.client.get("/").text)

    def test_finance_rejects_mismatched_response(self):
        self.set_mapping()
        self.http.side_effect = [response(STUDENT), response({
            "student_id": "TEST000002", "total": 100, "paid": 50, "remaining": 50,
        })]
        result = self.client.get("/students/1")
        self.assertIn(STUDENT["full_name"], result.text)
        self.assertIn("dữ liệu học phí không khớp", result.text)


if __name__ == "__main__":
    unittest.main()
