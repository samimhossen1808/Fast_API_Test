from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel,Field
from models import Users
from sqlalchemy.orm import Session
from typing import Annotated,Optional
from database import SessionLocal
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from fastapi.responses import JSONResponse
from jose import jwt, JWTError
from datetime import timedelta, datetime, timezone

router = APIRouter()

bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
OAuth2_bearer = OAuth2PasswordBearer(tokenUrl='login')

SECRET_KEY = '95947fef065f10e1f5eccfa1d7ff5e12a23fba9f8278495957ff649486d93c83'
ALGORITHM = 'HS256'

# This is Pydantic class...
class CreateUser(BaseModel):
    email: str
    username: str
    firstname: str
    lastname: str
    password: str
    role: str
    phone_number:str

# Ei pydantic class ta holo User er password bade baki sob kicu update korte parbe...
class UpdateUser(BaseModel):
    email: Optional[str] = Field(default=None)
    username: Optional[str] = Field(default=None)
    firstname: Optional[str] = Field(default=None)
    lastname: Optional[str] = Field(default=None)
    phone_number:Optional[str] = Field(default=None)


 # Ei class ta hobe password change korar jonno..
class UpdatePassword(BaseModel):
     current_password : str
     new_password : str
   
def authenticate_user(username, password, db):
    user = db.query(Users).filter(Users.username == username).first()

    if user is None:
        return False
    if bcrypt_context.verify(password, user.hash_password):
        return user
    else:
        return False


def create_access_token(username: str, user_id: int, role: str, expires_delta: timedelta):
    encode = {'sub': username, 'id': user_id, 'role': role}
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({'exp': expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: Annotated[str, Depends(OAuth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        username: str = payload.get('sub')
        user_id: int = payload.get('id')
        role: str = payload.get('role')

        if username is None or user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail='Could not validate user.',
                headers={'WWW-Authenticate': 'Bearer'},
            )
        return {'username': username, 'user_id': user_id, 'role': role}

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Could not validate user.',
            headers={'WWW-Authenticate': 'Bearer'},
        )


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]


@router.post('/createuser')
def create_user(db: db_dependency, new_user: CreateUser):
    user_model = Users(
        email=new_user.email,
        username=new_user.username,
        firstname=new_user.firstname,
        lastname=new_user.lastname,
        hash_password=bcrypt_context.hash(new_user.password),
        is_active=True,
        role=new_user.role,
        phone_number= new_user.phone_number,
    )
    db.add(user_model)
    db.commit()

    return JSONResponse(status_code=201, content={'message': 'User added Successfully'})


@router.post('/login')
def login_user(db: db_dependency, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail='Failed Authentication',headers={'WWW-Authenticate': 'Bearer'},)

    token = create_access_token(user.username, user.id, user.role, timedelta(minutes=20))
    return {'access_token': token, 'token_type': 'bearer'}


# User Update korar code
@router.put("/edituser", status_code=status.HTTP_200_OK)
def update_user(user: user_dependency, db: db_dependency, update_user: UpdateUser):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Failed Authentication")
    user = db.query(Users).filter(Users.id == user.get("user_id")).first()
   
    update_data = update_user.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(user, key, value)
    db.commit()
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "User Updated Successfully"})


# Password change..
@router.put("/passwordchange", status_code=status.HTTP_200_OK)
def update_password(user: user_dependency, db: db_dependency, update_password: UpdatePassword):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Failed Authentication")
    user = db.query(Users).filter(Users.id == user.get("user_id")).first()
   
    if not bcrypt_context.verify(update_password, user.hash_password):
        raise HTTPException(status_code= 401, detail = 'Wrong Password')
    
    user.hash_password = bcrypt_context.hash(update_password.new_password)
    db.add(user)
    
    db.commit()
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Password Updated Successfully"})