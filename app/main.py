from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()
from app.api.routes import router
from app.db.database import initialize_database

app = FastAPI(title="MailFlowX API", version="1.0.0")
app.include_router(router)


@app.on_event("startup")
def startup():
    initialize_database()
