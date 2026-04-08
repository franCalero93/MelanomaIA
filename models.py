from sqlalchemy import (
    BigInteger,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    String,
    Enum,
    JSON,
    Float,
    CheckConstraint
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from database import Base

# =========================
# ENUMS
# =========================

cases_status_enum = Enum(
    "CREATED",
    "IMAGE_UPLOADED",
    "PROCESSING",
    "DONE",
    "FAILED",
    name="cases_status"
)

images_provider_enum = Enum(
    "s3",
    "gcs",
    "azure",
    "local",
    name="images_provider"
)

users_role_enum = Enum(
    "user",
    "admin",
    name="users_role"
)


# =========================
# USERS
# =========================

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    username: Mapped[str | None] = mapped_column(String(50), unique=True, nullable=True)

    password_hash: Mapped[str] = mapped_column(String(100), nullable=False)

    role: Mapped[str] = mapped_column(users_role_enum, nullable=False, default="user")

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    consent_accepted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(ZoneInfo("Europe/Madrid"))
    )

    last_login: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    last_logout: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    cases = relationship("Case", back_populates="user")
    datos = relationship("Datos", back_populates="user")


# =========================
# CASES
# =========================

class Case(Base):
    __tablename__ = "cases"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
        nullable=False
    )

    status: Mapped[str] = mapped_column(cases_status_enum, nullable=False, default="CREATED")

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(ZoneInfo("Europe/Madrid"))
    )

    user = relationship("User", back_populates="cases")
    images = relationship("Image", back_populates="case")
    reports = relationship("Report", back_populates="case")
    inference_results = relationship("InferenceResult", back_populates="case")


# =========================
# IMAGES
# =========================

class Image(Base):
    __tablename__ = "images"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    case_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("cases.id"),
        nullable=False
    )

    url: Mapped[str] = mapped_column(Text, nullable=False)

    provider: Mapped[str] = mapped_column(images_provider_enum, nullable=False, default="local")

    cheksun: Mapped[str | None] = mapped_column(String(64))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(ZoneInfo("Europe/Madrid"))
    )

    case = relationship("Case", back_populates="images")


# =========================
# REPORTS
# =========================

class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    case_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("cases.id"),
        nullable=False
    )

    url_pdf: Mapped[str] = mapped_column(Text, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(ZoneInfo("Europe/Madrid"))
    )

    case = relationship("Case", back_populates="reports")


# =========================
# INTERFERENCE RESULTS
# =========================

class InferenceResult(Base):
    __tablename__ = "inference_results"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    case_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("cases.id"),
        nullable=False
    )

    model_version: Mapped[str] = mapped_column(String(50), nullable=False)

    result_json: Mapped[dict] = mapped_column(JSON, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(ZoneInfo("Europe/Madrid"))
    )

    case = relationship("Case", back_populates="inference_results")


# =========================
# DATOS
# =========================

class Datos(Base):
    __tablename__ = "datos"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    edad: Mapped[int] = mapped_column(Integer, nullable=True)
    antecedentes: Mapped[bool] = mapped_column(Boolean, nullable=True)
    profesion: Mapped[str | None] = mapped_column(String(100), nullable=True)
    codigo_postal: Mapped[str | None] = mapped_column(String(10), nullable=True)
    
    # Name fields from old database
    name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    first_surname: Mapped[str | None] = mapped_column(String(100), nullable=True)
    second_surname: Mapped[str | None] = mapped_column(String(100), nullable=True)
    birth_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Added field for weight support
    peso: Mapped[float | None] = mapped_column(Float, nullable=True)
    altura: Mapped[float | None] = mapped_column(Float, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(ZoneInfo("Europe/Madrid")))
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False, unique=True) # One profile per user mainly

    __table_args__ = (
        CheckConstraint('edad >= 0 AND edad <= 120', name='edad_check'),
    )

    # Relación con User
    user = relationship("User", back_populates="datos")
