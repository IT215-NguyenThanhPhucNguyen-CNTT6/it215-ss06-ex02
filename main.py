from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

class StudentSchema(BaseModel):
    code: str
    name: str
    email: str
    age: int

max_id_counter = 3

@app.post("/students")
def add_student(student: StudentSchema):
    global max_id_counter
    if not student.code.strip() or not student.name.strip() or not student.email.strip():
        raise HTTPException(status_code=400, detail="không được để trống")
    if student.age <=0:
        raise HTTPException(status_code=400, detail="tuổi phải lớn hơn 0")
    format_code = student.code.strip().upper()
    code_exists = any(s.get('code').upper() == format_code for s in students)
    if code_exists:
        raise HTTPException(status_code=400, detail="Mã học viên đã tồn tại")
    max_id_counter += 1
    new_student = {
        "id" : max_id_counter,
        "code" : format_code,
        "name" : student.name.strip().title(),
        "email" : student.email.strip().lower(),
        "age" : student.age
    }
    
@app.get("/students")
def get_students(
    keyword: str = None,
    min_age: int = None,
    max_age: int = None
):
    filtered_students = students
    if keyword:
        search_term = keyword.strip().lower()
        filtered_students = [
            s for s in filtered_students
            if search_term in s["name"].lower()
            or search_term in s["code"].lower()
            or search_term in s["email"].lower()
        ]
    if min_age is not None:
        filtered_students = [s for s in filtered_students if s["age"] >= min_age]
    if max_age is not None:
        filtered_students = [s for s in filtered_students if s["age"] <= max_age]
    return {"message": "Lấy danh sách thành công", "data": filtered_students}

@app.get("/students/{student_id}")
def get_student_by_id(student_id: int):
    curr_student = next((s for s in students if s.get('id') == student_id), None)
    
    if not curr_student:
        raise HTTPException(status_code=404, detail="Student not found.")
        
    return {"message": "Lấy chi tiết thành công", "data": curr_student}


@app.put("/students/{student_id}")
def update_student(student_id: int, student_update: StudentSchema):
    curr_student = next((s for s in students if s.get('id') == student_id), None)
    if not curr_student:
        raise HTTPException(status_code=404, detail="Student not found.")
        
    if not student_update.code.strip() or not student_update.name.strip() or not student_update.email.strip():
        raise HTTPException(status_code=400, detail="Mã, tên và email không được để trống.")
    if student_update.age <= 0:
        raise HTTPException(status_code=400, detail="Tuổi phải lớn hơn 0.")

    formatted_code = student_update.code.strip().upper()
    code_exists = any(s.get('code').upper() == formatted_code and s.get('id') != student_id for s in students)
    if code_exists:
        raise HTTPException(status_code=400, detail="Mã học viên đã tồn tại ở tài khoản khác!")

    curr_student.update({
        "code": formatted_code,
        "name": student_update.name.strip().title(),
        "email": student_update.email.strip().lower(),
        "age": student_update.age
    })
    return {"message": "Cập nhật thành công", "data": curr_student}


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    curr_student = next((s for s in students if s.get('id') == student_id), None)
    if not curr_student:
        raise HTTPException(status_code=404, detail="Student not found.")
        
    students.remove(curr_student)
    return {"message": "Xóa học viên thành công", "deleted_student": curr_student}