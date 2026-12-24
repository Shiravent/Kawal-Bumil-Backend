import enum
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import Enum, ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Role(str, enum.Enum):
    kapus = "kapus"
    bidan = "bidan"
    ibu_hamil = "ibu_hamil"


class StatusRisiko(str, enum.Enum):
    rendah = "rendah"
    sedang = "sedang"
    tinggi = "tinggi"


class StatusKehamilan(str, enum.Enum):
    berlangsung = "berlangsung"
    selesai = "selesai"
    keguguran = "keguguran"


class Village(Base):
    __tablename__ = "village"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))

    users: Mapped[list["User"]] = relationship(back_populates="village")


# ---------- User ----------
class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    nama: Mapped[str] = mapped_column(String(100))
    nik: Mapped[str] = mapped_column(String(16), unique=True, index=True)
    nomer_telepon: Mapped[str] = mapped_column(String(20))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password: Mapped[str] = mapped_column(String(255))  # simpan hash
    alamat: Mapped[Optional[str]] = mapped_column(Text)
    tanggal_lahir: Mapped[date]
    village_id: Mapped[int] = mapped_column(ForeignKey("village.id"))
    role: Mapped[Optional[Role]] = mapped_column(Enum(Role))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now()
    )

    village: Mapped["Village"] = relationship(back_populates="users")
    kehamilan: Mapped[list["Kehamilan"]] = relationship(back_populates="user")
    pemeriksaan: Mapped[list["Pemeriksaan"]] = relationship(back_populates="user")
    reset_password: Mapped[Optional["ResetPassword"]] = relationship(
        back_populates="user"
    )
    verifikasi_otp: Mapped[Optional["VerifikasiOtp"]] = relationship(
        back_populates="user"
    )


# ---------- Kehamilan ----------
class Kehamilan(Base):
    __tablename__ = "kehamilan"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    gravida: Mapped[Optional[int]]
    paritas: Mapped[Optional[int]]
    abortus: Mapped[Optional[int]]
    bb_awal: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2))
    status_risiko: Mapped[Optional[StatusRisiko]] = mapped_column(Enum(StatusRisiko))
    status_kehamilan: Mapped[StatusKehamilan] = mapped_column(
        Enum(StatusKehamilan),
        default=StatusKehamilan.berlangsung,
        server_default=StatusKehamilan.berlangsung.value,
    )
    hpht: Mapped[date]

    user: Mapped["User"] = relationship(back_populates="kehamilan")
    pemeriksaan: Mapped[list["Pemeriksaan"]] = relationship(back_populates="kehamilan")


class Pemeriksaan(Base):
    __tablename__ = "pemeriksaan"

    id: Mapped[int] = mapped_column(primary_key=True)
    kehamilan_id: Mapped[int] = mapped_column(ForeignKey("kehamilan.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    td_sistolik: Mapped[Optional[int]]
    td_diastolik: Mapped[Optional[int]]
    gula_darah: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2))
    denyut_jantung: Mapped[Optional[int]]
    suhu_tubuh: Mapped[Optional[Decimal]] = mapped_column(Numeric(4, 1))
    berat_badan: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2))
    tinggi_fundus: Mapped[Optional[Decimal]] = mapped_column(Numeric(4, 1))
    keluhan: Mapped[Optional[str]] = mapped_column(Text)
    catatan: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    kehamilan: Mapped["Kehamilan"] = relationship(back_populates="pemeriksaan")
    user: Mapped["User"] = relationship(back_populates="pemeriksaan")


# ---------- Auth ----------
class ResetPassword(Base):
    __tablename__ = "reset_password"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), unique=True)
    reset_token: Mapped[str] = mapped_column(String(255))
    expired_at: Mapped[datetime]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="reset_password")


class VerifikasiOtp(Base):
    __tablename__ = "verifikasi_otp"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), unique=True)
    otp_code: Mapped[str] = mapped_column(String(255))  # cukup untuk hash
    expired_at: Mapped[datetime]

    user: Mapped["User"] = relationship(back_populates="verifikasi_otp")
