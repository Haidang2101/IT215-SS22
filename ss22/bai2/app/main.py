from fastapi import FastAPI
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status

from fastapi.security import HTTPBearer
from fastapi.security import HTTPAuthorizationCredentials

from sqlalchemy.orm import Session

from ss22.bai2.app.database import Base,engine,get_db
from ss22.bai2.app.models import MedicalStaff
from ss22.bai2.app.schemas import RegisterRequest,LoginRequest, PrescriptionCreate
from ss22.bai2.app.auth import hash_password,verify_password,create_access_token,decode_access_token


app = FastAPI(title="MedCare E-Prescription API")

Base.metadata.create_all(
    bind=engine
)

security = HTTPBearer()

prescriptions = []


@app.post("/api/v1/medical/register")
def register(
    data: RegisterRequest,
    db: Session = Depends(get_db)
):
    existing_user = db.query(
        MedicalStaff
    ).filter(
        MedicalStaff.username == data.username
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username đã tồn tại"
        )

    new_user = MedicalStaff(
        username=data.username,
        hashed_password=hash_password(
            data.password
        ),
        role=data.role
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "statusCode": 201,
        "message": "Đăng ký tài khoản thành công",
        "data": {
            "id": new_user.id,
            "username": new_user.username,
            "role": new_user.role
        }
    }


@app.post("/api/v1/medical/login")
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):
    user = db.query(
        MedicalStaff
    ).filter(
        MedicalStaff.username == data.username
    ).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Thông tin đăng nhập không chính xác"
        )

    if not verify_password(
        data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Thông tin đăng nhập không chính xác"
        )

    access_token = create_access_token(
        username=user.username,
        role=user.role
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": 1200
    }


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(
        security
    )
):
    token = credentials.credentials

    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token không hợp lệ hoặc đã hết hạn"
        )

    username = payload.get("sub")
    role = payload.get("role")

    if username is None or role is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token không hợp lệ"
        )

    return {
        "username": username,
        "role": role
    }


@app.post("/api/v1/prescriptions")
def create_prescription(
    data: PrescriptionCreate,
    current_user: dict = Depends(
        get_current_user
    )
):
    if current_user["role"] != "doctor":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền ký đơn thuốc"
        )

    prescription = {
        "doctor": current_user["username"],
        "patient_name": data.patient_name,
        "medicine": data.medicine,
        "dosage": data.dosage
    }

    prescriptions.append(prescription)

    return {
        "message": "Ký đơn thuốc thành công",
        "data": prescription
    }


@app.get("/api/v1/prescriptions/view")
def view_prescriptions(
    current_user: dict = Depends(
        get_current_user
    )
):
    return {
        "username": current_user["username"],
        "role": current_user["role"],
        "data": prescriptions
    }