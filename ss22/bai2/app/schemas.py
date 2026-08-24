from typing import Literal

from pydantic import BaseModel
from pydantic import Field


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3)
    password: str = Field(min_length=6)
    role: Literal["doctor", "pharmacist"]


class LoginRequest(BaseModel):
    username: str
    password: str


class PrescriptionCreate(BaseModel):
    patient_name: str
    medicine: str
    dosage: str