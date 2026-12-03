from app.database import get_tuition_by_student_id
result = get_tuition_by_student_id("D24CQCC001")
print(result)
#{'student_id': 'D24CQCC001', 'total': 20000000, 'paid': 20000000}

