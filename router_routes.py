from fastapi import APIRouter, Depends, HTTPException,status,UploadFile, File, Form,Body
from sqlalchemy.orm import Session
from models_user import User,RefreshToken
from schema_auth import AccessTokenRequest, RefreshTokenRequest
from datetime import datetime, timedelta
from utility_dependencies import get_db
import random
import string
import jwt
from fastapi.security import OAuth2PasswordBearer
from datetime import datetime, timedelta
from utility_database import Base
import pandas as pd
from io import StringIO

router = APIRouter(prefix="/token",tags=["Auth"])
SECRET_KEY = "8742d47f47673b6b4379f6a5ba885973ffb96bfd276e189c3cd191fa4287a881"
ALGORITHM = "HS256"
ACCESS_EXPIRE = timedelta(days=1)
REFRESH_EXPIRE = timedelta(days=2)

def generate_password():
    digits = string.digits 
    password = ''.join(random.choice(digits) for i in range(6)) 
    return password

def get_current_user(token: str = Depends(OAuth2PasswordBearer(tokenUrl="token"))):
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    uuid: str = payload.get("sub")
    if uuid is None:raise credentials_exception
    return uuid

def create_jwt_token(data: dict, expires_delta: timedelta):
    to_encode = data.copy()
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(user_id: int):  
    data = {"sub": str(user_id), "exp": datetime.utcnow() + REFRESH_EXPIRE}
    refresh_token = create_jwt_token(data, REFRESH_EXPIRE)
    return refresh_token

def check_refresh_token(refresh_token:str):
        payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:return HTTPException(status_code=401, detail="invalid token")            
        jwt_token = create_jwt_token({"sub": user_id}, expires_delta = ACCESS_EXPIRE)
        return {"access_token": jwt_token, "token_type": "bearer"}

@router.post("/")
async def create_access_token(request_data:AccessTokenRequest,db: Session = Depends(get_db)):    
    email = request_data.email
    password = request_data.password
    user = db.query(User).filter(User.email == email).first()
    if user and password==user.password:
        jwt_token = create_jwt_token({"sub": user.uuid}, expires_delta=ACCESS_EXPIRE)
        refresh_token = create_refresh_token(user.uuid)
        db_token = RefreshToken(token=refresh_token)
        db.add(db_token)
        db.commit()
        db.refresh(db_token)
    else:raise HTTPException(status_code=401, detail="invalid credentials")   
    return {"access_token": jwt_token, "refresh_token": refresh_token, "token_type": "bearer"}

@router.post("/refresh")
async def refresh_token(request_data: RefreshTokenRequest, db: Session = Depends(get_db)):    
    refresh_token = request_data.refresh_token
    tokens = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()   
    if tokens is None:raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="refresh token has invalid")        
    else:new_refresh_token = check_refresh_token(refresh_token) 
    return new_refresh_token

@router.post("/logout")
async def refresh_token_destroy(request_data: RefreshTokenRequest, db: Session = Depends(get_db)):    
    refresh_token = request_data.refresh_token    
    tokens = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if tokens is None:raise HTTPException(status_code=404, detail="refresh token not found")
    db.delete(tokens)
    db.commit()  
    return {"detail":"refresh token deleted successfully"}


@router.post("/student")
async def add_details(
    file: UploadFile = File(default=None),
    questionPayload: str = Form(None),
    user_uuid: str = Depends(get_current_user),
    db: Session = Depends(get_db)):
        #try: s3_client.upload_fileobj(image.file,S3_BUCKET_NAME,filename,ExtraArgs={"ContentType": image.content_type})
        #except Exception as e:raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail=f"error while uploading into bucket")
        if not file.filename.endswith(".csv"):raise HTTPException(status_code=400, detail="csv not found")
        content = file.file.read().decode('windows-1252')
        csv_data = StringIO(content)
        filtered_df = pd.read_csv(csv_data)
        new_students=[]
        for _,row in filtered_df.iterrows():
            student_data = row
            new_students.append(student_data)
        return new_students

@router.post("/register")
async def registration(password:str=Body(None),email:str=Body(None),db: Session = Depends(get_db)):
        user = db.query(User).filter(User.email == email).first()
        if user:return {"details":"email already presents"}
        user = User(uuid = email,email=email,password=password)
        db.add(user)
        db.commit()
        return { "detail": "successful" }

