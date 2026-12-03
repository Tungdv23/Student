#api
from flask import Blueprint, jsonify
from app.services import get_tuition
import re

finance_bp = Blueprint("finance", __name__)

#api lay hoc phi
@finance_bp.route("/api/tuition/<student_id>", methods=["GET"])
def tuititon_detail(student_id):
    if not re.fullmatch(r"[A-Za-z0-9]{10}", student_id):
        return jsonify({
            "error": "Invalid student id",
            "message": "Ma sinh vien khong hop le"
        }), 400 #bad request

    tuition = get_tuition(student_id)
    if tuition is None:
        return jsonify({
            "error" : "Not Found",
            "message": "Khong tim thay thong tin hoc phi"
        }), 404 #not found
    #tra ket qua thanh cong:
    return jsonify({
        "student_id": tuition["student_id"],
        "total": tuition["total"],
        "paid": tuition["paid"],
        "remaining": tuition["remaining"]
    }), 200 #ok