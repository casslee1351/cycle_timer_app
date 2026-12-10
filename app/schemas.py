from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class CycleBase(BaseModel):
    station_name: str = Field(min_length=1, max_length=100)
    start_time: datetime
    end_time: Optional[datetime] = None
    notes: Optional[str] = Field(default=None, max_length=2000)

class CycleCreate(CycleBase):
    pass

class CycleRead(CycleBase):
    id: int

    class Config:
        from_attributes = True

class CycleUpdate(BaseModel):
    end_time: Optional[datetime] = None
    notes: Optional[str] = Field(default=None, max_length=500)

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=72)
    invite_code: str = Field(max_length=100)

class Token(BaseModel):
    access_token: str
    token_type: str

class StationAverage(BaseModel):
    station_name: str
    average_cycle_seconds: float
    completed_cycle_count: int

class LapCreate(BaseModel):
    note: Optional[str] = Field(default=None, max_length=500)

class LapRead(BaseModel):
    id: int
    cycle_id: int
    recorded_at: datetime
    note: Optional[str] = None
    lap_number: int
    elapsed_since_previous_seconds: float

    class Config:
        from_attributes = True