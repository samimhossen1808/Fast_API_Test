from typing import Annotated, Optional
from fastapi import FastAPI, Depends, HTTPException, status, Path, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
import models
from database import engine, get_db
from models import Todos,Users
from router import auth, admin
from router.auth import get_current_user

app = FastAPI()

models.Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(admin.router)

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

class TodoRequest(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=250)
    priority: int = Field(gt=0, lt=6)
    complete: bool = False

class TodoUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, min_length=1, max_length=250)
    priority: Optional[int] = Field(default=None, gt=0, lt=6)
    complete: Optional[bool] = Field(default=None)

@app.get("/", status_code=status.HTTP_200_OK)
def read_todos(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Failed Authentication")
    return db.query(Todos).filter(Todos.owner_id == user.get("user_id")).all()

@app.get("/todo/{todo_id}", status_code=status.HTTP_200_OK)
def read_specific_todo(user: user_dependency, db: db_dependency, todo_id: int = Path(gt=0)):
    
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Failed Authentication")
    
    todo = db.query(Todos).filter(Todos.owner_id == user.get("user_id")).filter(Todos.id == todo_id).first()
    
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo Not Found")
    return todo

@app.post("/create/", status_code=status.HTTP_201_CREATED)
def create_todos(user: user_dependency, db: db_dependency, new_todo: TodoRequest):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Failed Authentication")
    todo_model = Todos(**new_todo.model_dump(), owner_id=user.get("user_id"))
    db.add(todo_model)
    db.commit()
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "Data added Successfully"})

@app.put("/edit/{todo_id}", status_code=status.HTTP_200_OK)
def update_todo(user: user_dependency, db: db_dependency, update_todo: TodoUpdate, todo_id: int = Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Failed Authentication")
    todo = db.query(Todos).filter(Todos.owner_id == user.get("user_id")).filter(Todos.id == todo_id).first()
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo Not Found")
    update_data = update_todo.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(todo, key, value)
    db.commit()
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Data Updated Successfully"})

@app.delete("/delete/{todo_id}", status_code=status.HTTP_200_OK)
def delete_todos(user: user_dependency, db: db_dependency, todo_id: int = Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Failed Authentication")
    todo = db.query(Todos).filter(Todos.owner_id == user.get("user_id")).filter(Todos.id == todo_id).first()
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo Not Found")
    db.delete(todo)
    db.commit()
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Data Deleted Successfully"})


@app.get("/user", status_code=status.HTTP_200_OK)
def read_todos(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Failed Authentication")
    
    return db.query(Users).filter(Users.owner_id == user.get("user_id")).first()


