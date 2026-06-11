from database import engine, Base
import models # Make sure models are loaded for Base.metadata
print("Connecting to DB...")
Base.metadata.create_all(bind=engine)
print("DB check complete.")
