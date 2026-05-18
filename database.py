

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-28a4e09405b94842861185adb4f4a13f-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzkwODI1MzMsInAiOnsicm9hIjp7Im5zIjpbIjAxOWUzOTk1LTExMDEtN2UzYy05ZmJkLTAzZjM0MGI3ZWRmMSJdfSwicnciOnsibnMiOlsiMDE5ZTM5OTUtMTEwMS03ZTNjLTlmYmQtMDNmMzQwYjdlZGYxIl19fSwicmlkIjoiODc3YjQ4ZGUtODUzZC00YmI5LWEyNTgtNmJkYjgzMDRmY2QxIn0.lHA2mtqyPXyzaZaVDtwv825S5WXp98cB9EPmuFT7UgMEkS-xzVUfARtTCBaZUlToiX3MciGO2V_VtShOBNwRBA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

