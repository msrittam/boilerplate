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

#88888888888for asking frontend data with list and optional
#88888888888for getting indian time zone
#88888888888for using like is orderby notin delete update distinct count and limit operator inside sqlalchamy
#88888888888for using and in and or operator inside sqlalchamy
#88888888888for adding data inside firestore
#88888888888for adding students in bulk
#88888888888sending students the push notification
#88888888888razorpay creating order and fetching order status and verifiying payment
#88888888888for converting html into pdf
#88888888888chatterbot code
#88888888888for removing swagger documentation from server
#88888888888below api for for having middleware for every api
#88888888888for exposing static files
#88888888888websocket connection
#88888888888below code for sending zepto email with ccemail and attachments
#88888888888for saving files inside directory
#88888888888for saving data inside stylesheets
#88888888888for saving screenshots inside drive
#import pytz
#import razorpay
#import firebase_admin
#from firebase_admin import messaging
#from firebase_admin import firestore
#from firebase_admin import credentials
#from sqlalchemy import and_,or_,in_
#from xhtml2pdf import pisa
#from chatterbot import ChatBot
#from typing import Optional, List#88888888888for asking frontend data with list and optional
#from chatterbot.trainers import ChatterBotCorpusTrainer
#from chatterbot.trainers import ListTrainer
#cred = credentials.Certificate(data)
#firebase_admin.initialize_app(cred)
#firestoredb=firestore.client()
#razorpay_client = razorpay.Client(auth=(razorpayKeyId,razorpayKeySecret))
def extraServices():
    #88888888888for getting indian time zone
    #indian_timezone = pytz.timezone("Asia/Kolkata")
    #indian_timestamp = datetime.now(indian_timezone)
    #88888888888for using like is orderby notin delete update distinct count and limit operator inside sqlalchamy
    #if search is not None:query=query.filter(User.email.ilike(f"%{search}%"))
    #filter(Assessment.internship_id.is_(None)).order_by(Internship.completed_at).limit(10000).all()
    #internshipResponse=db.query(Internship).filter(Internship.internship_id.in_(internship_change)).update({"is_assessment":"1"})
    #db.query(Internship).filter(Internship.internship_id.in_(internship_change)).delete(synchronize_session=False)
    #totalRecords = query.distinct(User.email).filter(User.email.not_in([email])).count()
    #88888888888for using and in and or operator inside sqlalchamy
    #archived_user_records=db.query(User).join(Profile).filter(User.email.in_(all_emails),or_(and_(Profile.institute_id == institute_id),and_(Profile.pg_institute_id == institute_id))).all()
    #88888888888for adding data inside firestore
    #usersEachString=str(userid)
    #firestoredbDoc=firestoredb.collection("dashboard").document(usersEachString).get()
    #if firestoredbDoc.exists:firestoredb.collection("dashboard").document(usersEachString).update({"used":firestore.Increment(dashboardLength)})
    #firestoredb.collection('dashboard').document(userDocument).set(firebaseData)
    #88888888888for adding students in bulk
    #db.bulk_insert_mappings(User,new_studentsArrayListWithHashMaps)
    #db.commit()
    #88888888888sending students the push notification
    #firebase_message = messaging.Message(notification=messaging.Notification(title="title",body="message"),token="token")
    #response = messaging.send(firebase_message)
    #88888888888razorpay creating order and fetching order status and verifiying payment
    ##data = {"amount":rupees,"currency":"INR",
    #"receipt":"subscription","payment_capture":1}
    #razorpay_order = razorpay_client.order.create(data)
    #razorpay_order= razorpay_client.order.fetch(order_id)
    #if razorpay_order is None:return "orderNotAvailable"
    #params={"razorpay_order_id":payment.razorpay_order_id,
    #"razorpay_payment_id":payment.razorpay_payment_id,"razorpay_signature":payment.razorpay_signature}
    #if not razorpay_client.utility.verify_payment_signature(params):return "paymentVerificationUnsuccessful"
    #88888888888for converting html into pdf
    #pdf_bytes_io = io.BytesIO()
    #pisa_status = pisa.CreatePDF(io.StringIO("html_content"), dest=pdf_bytes_io)
    #if pisa_status.err:return "error"
    #pdf_bytes = pdf_bytes_io.getvalue()
    #return base64.b64encode(pdf_bytes).decode("utf-8")
    #88888888888chatterbot code
    #english_bot = ChatBot("NewChatterbot")
    #trainer = ChatterBotCorpusTrainer(english_bot)
    #trainer.train("chatterbot.corpus.english")
    #trainer.train("chatterbot.corpus.english.greetings")
    #trainer.train("chatterbot.corpus.english.conversations")
    #trainer = ListTrainer(english_bot)
    #print(str(english_bot.get_response("hello")))
    #88888888888for removing swagger documentation from server
    #app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
    #88888888888below api for for having middleware for every api
    #@app.middleware("http")
    #async def middleware(request:Request,call_next):
    #response=await call_next(request)
    #print(len(request.path_params))
    #print(str(request.method))
    #print(str(request.url.path))
    #return response
    #88888888888for exposing static files
    #ongoing=Path(__file__).parent/"ongoing"
    #app.mount("/ongoing",StaticFiles(directory=ongoing),name="ongoing")
    #88888888888websocket connection
    #class ConnectionManager:
    #    def __init__(self):
    #        self.active_connections:List[WebSocket]=[]
    #    async def connect(self,websocket:WebSocket):
    #        await websocket.accept()
    #        self.active_connections.append(websocket)
    #    def disconnect(self,websocket:WebSocket):
    #        self.active_connections.remove(websocket)
    #    async def send_message(self,message:str,websocket:WebSocket):
    #        await websocket.send_text(message)
    #    async def broadcast(self,message:str):
    #        for connection in self.active_connections:
    #            await connection.send_text(message)
    #manager=ConnectionManager()
    #await manager.connect(websocket)
    #if documentsResponse1 is None:await manager.broadcast(json.dumps([]))
    #await manager.broadcast(json.dumps(documentsResponse1))
    #try:data=await websocket.receive_text()
    #except WebSocketDisconnect:manager.disconnect(websocket)
    #88888888888below code for sending zepto email with ccemail and attachments
    #headers = {"accept":"application/json","authorization": "authorization",
    #"cache-control":"no-cache","content-type":"application/json"}
    #data = {"from": {"address": "senders email","name":"name"},
    #"to":[{"email_address":{"address":"recipientemail","name":"recipient_name"}}],
    #"cc":[{"email_address":{"address":"recipientemail","name":"recipient_name"}}],
    #"subject":"subject","htmlbody":"html_body","textbody":"you have a new message",
    #"attachments":[{"name":"report.csv","content":base64_csv,"mime_type": "text/csv"}]}
    #response = requests.post("api_versions_email", headers=headers, data=json.dumps(data))
    #response.raise_for_status()
    #def generate_csv_base64(data):
    #if not data:return ""
    #output = io.StringIO()
    #writer = csv.DictWriter(output,fieldnames=data[0].keys())
    #writer.writeheader()
    #writer.writerows(data)
    #csv_string = output.getvalue()
    #output.close()
    #csv_base64 = base64.b64encode(csv_string.encode('utf-8')).decode('utf-8')
    #return csv_base64
    #88888888888for saving files inside directory
    #with open(UploadFile.filename,"wb") as buffer:buffer.write(upload_file.file.read())
    #88888888888for saving data inside stylesheets
    #from google.oauth2 import service_account
    #from googleapiclient.discovery import build
    #scopes=["https://www.googleapis.com/auth/spreadsheets"]
    #credentials=service_account.Credentials.from_service_account_file("service_account.json",scopes=scopes)
    #service=build("sheets","v4",credentials=credentials)
    #sheet=service.spreadsheets()
    #def read_sheet(spreadsheet_id:str,range_:str):
    #result=sheet.values().get(spreadsheetId=spreadsheet_id,range=range_).execute()
    #return result.get("values",[])
    #def write_sheet(spreadsheet_id:str,range_:str,values:list):
    #body={"values":values}
    #sheet.values().clear(spreadsheetId=spreadsheet_id,range=range_).execute()
    #result=sheet.values().update(spreadsheetId=spreadsheet_id,range=range_,valueInputOption="RAW",body=body).execute()
    #return result
    #88888888888for saving screenshots inside drive
    #from google.oauth2.credentials import Credentials
    #from google.auth.transport.requests import Request
    #from googleapiclient.discovery import build
    #from googleapiclient.http import MediaIoBaseUpload
    #scopes=["https://www.googleapis.com/auth/drive.file"]
    #def ensure_auth2():
    ##if not TOKEN_PATH.exists():raise HTTPException(status_code=401,detail="refresh_token missing")
    ##with open(TOKEN_PATH,"r") as f:token_data = json.load(f)
    ##refresh_token = token_data.get("refresh_token")
    ##if not refresh_token:raise HTTPException(status_code=401,detail="refresh_token missing")
    ##creds = Credentials(None,refresh_token=refresh_token,token_uri="https://oauth2.googleapis.com/token",client_id=client_id,client_secret=client_secret,scopes=scopes)
    ##try:creds.refresh(Request())
    ##except Exception as e:raise HTTPException(status_code=401,detail="auth failed")
    ##return build("drive","v3",credentials=creds)
    #service=ensure_auth2()
    #temp_path=filename
    #file_metadata={"name":"filename"}
    #file_metadata["parents"]=["folderid"]
    #media=MediaFileUpload(str(temp_path),mimetype=attachment.content_type,resumable=False)
    #uploaded=(service.files().create(body=file_metadata,media_body=media,fields="id,name,webViewLink,webContentLink").execute())
    #webViewLinkCopy=str(uploaded["webViewLink"])
    pass
