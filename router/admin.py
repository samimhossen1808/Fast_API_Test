from fastapi import APIRouter, Depends, HTTPException, status
from models import Users, Todos
from sqlalchemy.orm import Session
from typing import Annotated
from database import SessionLocal
from fastapi.responses import JSONResponse
from router.auth import get_current_user

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]


# Admin sob user er sob todo dekhte parbe
@router.get('/admin/todo', status_code=status.HTTP_200_OK)
def read_all(user: user_dependency, db: db_dependency):
    if user is None or user.get('role') != 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Failed Authentication')

    return db.query(Todos).all()


# Admin sob user er details dekhte parbe
@router.get('/admin/users', status_code=status.HTTP_200_OK)
def read_all_users(user: user_dependency, db: db_dependency):
    if user is None or user.get('role') != 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Failed Authentication')

    return db.query(Users).all()


# Admin je kono todo delete korte parbe
@router.delete('/admin/delete/{todo_id}', status_code=status.HTTP_200_OK)
def delete_todos_by_admin(user: user_dependency, db: db_dependency, todo_id: int):
    if user is None or user.get('role') != 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Failed Authentication')

    todo = db.query(Todos).filter(Todos.id == todo_id).first()
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Todo Not Found')

    db.query(Todos).filter(Todos.id == todo_id).delete()
    db.commit()
    return JSONResponse(status_code=200, content={'message': 'Data Deleted Successfully'})