import bcrypt
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey, text
from sqlalchemy.orm import DeclarativeBase, relationship, Session
from datetime import datetime, timezone

engine = create_engine("sqlite:///nike_analytics.db", echo=False)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    password_hash = Column(String, nullable=False)
    mobile_number = Column(String, default="")
    files = relationship("UploadedFile", back_populates="user", cascade="all, delete")


class UploadedFile(Base):
    __tablename__ = "uploaded_files"
    id = Column(Integer, primary_key=True)
    file_name = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    created_on = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="files")


def init_db():
    Base.metadata.create_all(engine)


def get_session() -> Session:
    return Session(engine)


def create_user(first_name: str, last_name: str, email: str, password: str, mobile: str) -> User | None:
    pw_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    with get_session() as s:
        if s.execute(text("SELECT id FROM users WHERE email=:e"), {"e": email}).first():
            return None
        user = User(first_name=first_name, last_name=last_name, email=email,
                    password_hash=pw_hash, mobile_number=mobile)
        s.add(user)
        s.commit()
        s.refresh(user)
        return user


def verify_login(email: str, password: str) -> User | None:
    with get_session() as s:
        row = s.execute(text("SELECT * FROM users WHERE email=:e"), {"e": email}).mappings().first()
        if row and bcrypt.checkpw(password.encode(), row["password_hash"].encode()):
            return s.get(User, row["id"])
        return None


def get_user(user_id: int) -> User | None:
    with get_session() as s:
        return s.get(User, user_id)


def update_user(user_id: int, first_name: str, last_name: str, email: str,
                mobile: str, new_password: str | None = None) -> bool:
    with get_session() as s:
        user = s.get(User, user_id)
        if not user:
            return False
        user.first_name = first_name
        user.last_name = last_name
        user.email = email
        user.mobile_number = mobile
        if new_password:
            user.password_hash = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt()).decode()
        s.commit()
        return True


def add_file(user_id: int, file_name: str, file_path: str) -> UploadedFile:
    with get_session() as s:
        f = UploadedFile(file_name=file_name, file_path=file_path, user_id=user_id)
        s.add(f)
        s.commit()
        s.refresh(f)
        return f


def get_user_files(user_id: int) -> list[dict]:
    with get_session() as s:
        rows = s.execute(
            text("""
                SELECT f.id, f.file_name, f.file_path, f.created_on,
                       u.first_name || ' ' || u.last_name AS uploaded_by
                FROM uploaded_files f JOIN users u ON f.user_id = u.id
                WHERE f.user_id = :uid ORDER BY f.created_on DESC
            """),
            {"uid": user_id}
        ).mappings().all()
        return [dict(r) for r in rows]
