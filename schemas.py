from datetime import date

from pydantic import BaseModel, ConfigDict, EmailStr
from decimal import Decimal


class KehamilanCreate(BaseModel):
    # table users
    nama: str
    nomer_telepon: str
    email: EmailStr
    nik: str
    village_id: int

    # table kehamilan
    gravida: int
    paritas: int
    abortus: int
    bb_awal: Decimal
    hpht: date


class KehamilanOut(KehamilanCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
