#3
from app.database import get_tuition_by_student_id

def get_tuition(student_id):
    tuition = get_tuition_by_student_id(student_id)

    if tuition is None:
        return None
    tuition["remaining"] = tuition["total"] - tuition["paid"]
    #xu ly remaining
    return tuition