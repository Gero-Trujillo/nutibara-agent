from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from uuid import UUID
from datetime import datetime, date

# -------- General Info --------
class GeneralInfoBase(BaseModel):
    business_name: Optional[str] = None
    whatsapp_number: Optional[int] = None
    city: Optional[str] = None
    address: Optional[str] = None
    website: Optional[str] = None
    schedule: Optional[str] = None
    instagram: Optional[str] = None
    facebook: Optional[str] = None
    tiktok: Optional[str] = None
    check_in: Optional[str] = None
    check_out: Optional[str] = None
    curiosities: Optional[str] = None

class GeneralInfoResponse(GeneralInfoBase):
    id: UUID
    created_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

# -------- Catalog --------
class CatalogBase(BaseModel):
    service_name: Optional[str] = None
    service_description: Optional[str] = None
    price: Optional[str] = None

class CatalogResponse(CatalogBase):
    id: UUID
    created_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

# -------- Users --------
class UserBase(BaseModel):
    name: Optional[str] = None
    lastname: Optional[str] = None
    phone_number: Optional[str] = None
    document: Optional[str] = None
    email: Optional[str] = None

class UserResponse(UserBase):
    id: UUID
    created_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

# -------- Employees --------
class EmployeeBase(BaseModel):
    name: Optional[str] = None
    lastname: Optional[str] = None
    document: Optional[str] = None
    phone_number: Optional[str] = None
    role: Optional[str] = None
    # No exponemos el password en los esquemas base por seguridad

class EmployeeResponse(EmployeeBase):
    id: UUID
    created_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

# -------- Reservas --------
class ReservaBase(BaseModel):
    room_number: Optional[int] = None
    from_date: Optional[date] = Field(None, alias="from")
    to_date: Optional[date] = Field(None, alias="to")
    owner_fullname: Optional[str] = None
    owner_document: Optional[str] = None
    owner_phone: Optional[str] = None

class ReservaResponse(ReservaBase):
    id: UUID
    created_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

# -------- Services --------
class ServiceBase(BaseModel):
    service_name: Optional[str] = None
    description: Optional[str] = None

class ServiceResponse(ServiceBase):
    id: UUID
    created_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

# -------- Rooms --------
class RoomBase(BaseModel):
    room_number: Optional[int] = None
    type: Optional[str] = None
    isAvaliable: Optional[bool] = None

class RoomResponse(RoomBase):
    id: int
    created_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

