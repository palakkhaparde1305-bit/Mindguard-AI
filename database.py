from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# DB path is configurable via env var so it can point at a Render persistent
# disk (e.g. /var/data/database.db). Without a persistent disk, SQLite on
# Render's free tier resets on every deploy/restart, so set DATABASE_PATH
# to a mounted disk path in production if you need data to survive deploys.
DATABASE_PATH = os.getenv("DATABASE_PATH", "./database.db")

# SQLite fails with "unable to open database file" (not a clearer error) if
# the parent directory doesn't exist yet — e.g. DATABASE_PATH points at
# /var/data/database.db but no persistent disk is mounted there, or it's the
# very first boot before the disk has been initialized. Create the directory
# proactively so the app can at least start; if this is meant to be a Render
# persistent disk, make sure one is actually attached in the dashboard
# (Settings -> Disks) with a mount path matching this directory, or the data
# here won't survive a redeploy.
db_dir = os.path.dirname(DATABASE_PATH)
if db_dir:
    os.makedirs(db_dir, exist_ok=True)

SQLALCHEMY_DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# Create engine with SQLite specific settings.
# NOTE: pool_size/max_overflow are QueuePool-only args and are NOT valid for
# SQLite's default SingletonThreadPool/NullPool — passing them raises
# "TypeError: Invalid argument(s) ... pool_size" on modern SQLAlchemy.
# check_same_thread=False is the only override SQLite needs here.
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()

def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Create all tables if they don't exist"""
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Database initialized successfully")
    except Exception as e:
        print(f"⚠️ Database init warning: {e}")