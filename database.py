from sqlmodel import SQLModel, create_engine, Session

# Yahan apni Neon connection string lazmi dalein
DATABASE_URL = "postgresql://neondb_owner:npg_6Or2GEsapCZH@ep-dawn-voice-a7k9phej-pooler.ap-southeast-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require"

engine = create_engine(DATABASE_URL)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session