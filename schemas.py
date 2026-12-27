from datetime import date
import decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator
from decimal import Decimal


class KehamilanCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    # table users
    nama: str = Field(min_length=1, max_length=100)
    nomor_telepon: str = Field(min_length=8, max_length=20)
    email: EmailStr
    nik: str = Field(pattern=r"^\d{16}$")
    village_id: int
    tanggal_lahir: date

    # table kehamilan
    gravida: int = Field(ge=1)
    paritas: int = Field(ge=0)
    abortus: int = Field(ge=0)
    bb_awal: Decimal = Field(gt=0, max_digits=5, decimal_places=2)
    hpht: date

    @model_validator(mode="after")
    def data_check(self):
        if self.paritas + self.abortus >= self.gravida:
            raise ValueError("Gravida harus lebih besar dari paritas + abortus")
        if self.hpht > date.today():
            raise ValueError("Tanggal HPHT tidak valid")
        return self


class VillageRingkas(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class UserRingkas(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nama: str
    nik: str
    nomor_telepon: str
    village: VillageRingkas


class KehamilanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    gravida: int
    paritas: int
    abortus: int
    bb_awal: Decimal
    hpht: date
    user: UserRingkas


class KehamilanPage(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    page: int
    size: int
    total: int
    total_pages: int
    data: list[KehamilanOut]
