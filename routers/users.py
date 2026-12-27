from math import ceil

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload
from pwdlib import PasswordHash

from models import Kehamilan, User, Village
from schemas import KehamilanOut, KehamilanCreate, KehamilanPage

from database import get_db

router = APIRouter(prefix="/user", tags=["users"])

FIELD_KEHAMILAN = {"gravida", "paritas", "abortus", "bb_awal", "hpht"}
password_hash = PasswordHash.recommended()


@router.post("/kehamilan", status_code=201)
def create_kehamilan(
    data: KehamilanCreate,
    db: Session = Depends(get_db),
):
    check = db.scalar(
        select(User.id).where(
            or_(
                User.nomor_telepon == data.nomor_telepon,
                User.email == data.email,
                User.nik == data.nik,
            )
        )
    )

    if check:
        raise HTTPException(
            409,
            "Data diri seperti nomor telepon, email dan nik telah terdaftar",
        )

    first_name = data.nama.split(" ")[0].capitalize()
    birth_year = data.hpht.year
    passwd = f"{first_name}{birth_year}"
    user = User(
        **data.model_dump(exclude=FIELD_KEHAMILAN), password=password_hash.hash(passwd)
    )

    kehamilan = Kehamilan(**data.model_dump(include=FIELD_KEHAMILAN), user=user)

    db.add(kehamilan)
    db.commit()
    db.refresh(kehamilan)
    return kehamilan


@router.get("/kehamilan", status_code=201, response_model=KehamilanPage)
def get_kehamilan(
    page: int = Query(1, ge=1),
    size: int = Query(10, le=100, ge=1),
    db: Session = Depends(get_db),
):
    total = db.scalar(select(func.count()).select_from(Kehamilan)) or 0

    statement = (
        select(Kehamilan)
        .options(joinedload(Kehamilan.user).joinedload(User.village))
        .order_by(Kehamilan.id.desc())
        .offset((page - 1) * size)
        .limit(size)
    )

    return {
        "page": page,
        "size": size,
        "total": total,
        "total_pages": ceil(total / size),
        "data": db.scalars(statement).all(),
    }
