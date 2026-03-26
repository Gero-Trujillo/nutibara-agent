from sqlalchemy import Column, String, BigInteger, DateTime, Date, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base
import uuid

Base = declarative_base()

class GeneralInfo(Base):
    __tablename__ = "general_info"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(DateTime(timezone=True))
    business_name = Column(String)
    whatsapp_number = Column(BigInteger)
    city = Column(String)
    address = Column(String)
    website = Column(String)
    schedule = Column(String)
    instagram = Column(String)
    facebook = Column(String)
    tiktok = Column(String)
    check_in = Column(String)
    check_out = Column(String)
    curiosities = Column(String)

class Catalog(Base):
    __tablename__ = "catalog"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(DateTime(timezone=True))
    service_name = Column(String)
    service_description = Column(String)
    price = Column(String)
    
class Settings(Base):
    __tablename__ = "settings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(DateTime(timezone=True))
    tone = Column(String)
    fallback_msg = Column(String)

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(DateTime(timezone=True))
    name = Column(String)
    lastname = Column(String)
    phone_number = Column(String)
    document = Column(String)
    email = Column(String)

class Employee(Base):
    __tablename__ = "employees"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(DateTime(timezone=True))
    name = Column(String)
    lastname = Column(String)
    document = Column(String)
    phone_number = Column(String)
    password = Column(String)
    role = Column(String)

class Reserva(Base):
    __tablename__ = "reservas"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(DateTime(timezone=True))
    room_number = Column(BigInteger)
    from_date = Column("from", Date)
    to_date = Column("to", Date)
    owner_fullname = Column(String)
    owner_document = Column(String)
    owner_phone = Column(String)

class Service(Base):
    __tablename__ = "services"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(DateTime(timezone=True))
    service_name = Column(String)
    description = Column(String)

class Room(Base):
    __tablename__ = "rooms"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    created_at = Column(DateTime(timezone=True))
    room_number = Column(BigInteger)
    type = Column(String)
    isAvaliable = Column(Boolean)

