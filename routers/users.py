from fastapi import APIRouter, Depends
from requests import Session

from database import get_db

router = APIRouter(prefix="/user", tags=["users"])


@router.post("/kehamilan/", status_code=201)
def create_kehamilan(db: Session = Depends(get_db)):
    pass


@router.get("/kehamilan/", status_code=201)
def get_kehamilan(db: Session = Depends(get_db)):
    pass
