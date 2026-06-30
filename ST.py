"""
[Sáng tạo] Xử lý đăng ký học viên với Request Body
API: POST /students/register
"""

import random
import string
from typing import Optional

from fastapi import FastAPI, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, Field, field_validator

app = FastAPI(title="Student Registration API")


# 1. SCHEMA (REQUEST BODY) - PYDANTIC BASEMODEL
class StudentRegister(BaseModel):
    full_name: str = Field(..., description="Họ tên học viên, tối thiểu 3 ký tự")
    email: EmailStr = Field(..., description="Email học viên, đúng định dạng")
    age: int = Field(..., description="Tuổi học viên, từ 15 đến 60")
    phone: str = Field(..., description="Số điện thoại, chỉ chứa chữ số, 10-11 số")
    course: str = Field(..., min_length=1, description="Khóa học đăng ký")
    note: Optional[str] = Field(default=None, description="Ghi chú thêm (không bắt buộc, tối đa 200 ký tự)")

    # --- Quy tắc full_name: không rỗng, tối thiểu 3 ký tự ---
    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("full_name không được để trống")
        if len(cleaned) < 3:
            raise ValueError("full_name phải có độ dài tối thiểu 3 ký tự")
        # Chuẩn hóa: viết hoa chữ cái đầu mỗi từ
        return " ".join(word.capitalize() for word in cleaned.split())

    # --- Quy tắc age: số nguyên, từ 15 đến 60 ---
    @field_validator("age")
    @classmethod
    def validate_age(cls, value: int) -> int:
        if value < 15:
            raise ValueError("age phải từ 15 trở lên")
        if value > 60:
            raise ValueError("age phải nhỏ hơn hoặc bằng 60")
        return value

    # --- Quy tắc phone: chỉ chứa chữ số, độ dài 10-11 ---
    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned.isdigit():
            raise ValueError("phone chỉ được chứa chữ số")
        if not (10 <= len(cleaned) <= 11):
            raise ValueError("phone phải có độ dài từ 10 đến 11 số")
        return cleaned

    # --- Quy tắc note: không bắt buộc, tối đa 200 ký tự ---
    @field_validator("note")
    @classmethod
    def validate_note(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        cleaned = value.strip()
        if len(cleaned) > 200:
            raise ValueError("note không được vượt quá 200 ký tự")
        # Chuẩn hóa: chuyển về chữ thường (theo ví dụ response mẫu của đề bài)
        return cleaned.lower()


# 2. XỬ LÝ LỖI VALIDATION
# Đảm bảo server KHÔNG crash khi client gửi dữ liệu sai:
# FastAPI tự bắt lỗi Pydantic và mình custom lại format trả về
# cho rõ ràng, dễ đọc hơn.
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    errors = []
    for err in exc.errors():
        field = ".".join(str(loc) for loc in err["loc"] if loc != "body")
        errors.append({"field": field, "message": err["msg"]})
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"message": "Đăng ký học viên thất bại", "errors": errors},
    )


# 3. SÁNG TẠO THÊM: TẠO MÃ ĐĂNG KÝ HỌC VIÊN
def generate_registration_code() -> str:
    """Sinh mã đăng ký dạng HV-XXXXXX (6 ký tự chữ + số, viết hoa)."""
    random_part = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"HV-{random_part}"


# 4. ENDPOINT: POST /students/register
@app.post("/students/register", status_code=status.HTTP_201_CREATED)
def register_student(student: StudentRegister):
    """
    Đăng ký học viên mới.

    Dữ liệu trong `student` đã được Pydantic validate và chuẩn hóa
    (full_name viết hoa chữ cái đầu, phone/email đúng định dạng,
    note nếu có thì viết thường và không vượt quá 200 ký tự).
    """
    registration_code = generate_registration_code()

    response_data = student.model_dump()
    response_data["registration_code"] = registration_code

    return {
        "message": "Đăng ký học viên thành công",
        "data": response_data,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)