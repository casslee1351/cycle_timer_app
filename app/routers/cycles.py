from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Float
from typing import List, Optional

from app.database import get_db
from app.security import get_current_user
from app import models, schemas

router = APIRouter(prefix="/cycles", tags=["cycles"])

@router.post("/", response_model=schemas.CycleRead)
def create_cycle(cycle: schemas.CycleCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db_cycle = models.Cycle(**cycle.model_dump())
    db.add(db_cycle)
    db.commit()
    db.refresh(db_cycle)
    return db_cycle

@router.get("/open", response_model=Optional[schemas.CycleRead])
def get_open_cycle(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return (
        db.query(models.Cycle)
        .filter(models.Cycle.end_time.is_(None))
        .order_by(models.Cycle.start_time.desc())
        .first()
    )

@router.get("/{cycle_id}", response_model=schemas.CycleRead)
def read_cycle(cycle_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db_cycle = db.query(models.Cycle).filter(models.Cycle.id == cycle_id).first()
    if db_cycle is None:
        raise HTTPException(status_code=404, detail="Cycle not found")
    return db_cycle

@router.get("/", response_model=List[schemas.CycleRead])
def list_cycles(station_name: Optional[str] = None, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user), limit: int = Query(50, ge=1, le=200),
offset: int = Query(0, ge=0),):
    query = db.query(models.Cycle)
    if station_name is not None:
        query = query.filter(models.Cycle.station_name == station_name)
    return query.order_by(models.Cycle.start_time.desc()).offset(offset).limit(limit).all()

@router.patch("/{cycle_id}", response_model=schemas.CycleRead)
def update_cycle(cycle_id: int, update: schemas.CycleUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db_cycle = db.query(models.Cycle).filter(models.Cycle.id == cycle_id).first()
    if db_cycle is None:
        raise HTTPException(status_code=404, detail="Cycle not found")
    
    update_data = update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_cycle, field, value)
    db.commit()
    db.refresh(db_cycle)
    return db_cycle

@router.get("/analytics/average-by-station", response_model=List[schemas.StationAverage])
def average_cycle_time_by_station(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    # duration_seconds = func.avg(func.julianday(models.Cycle.end_time) - func.julianday(models.Cycle.start_time)) * 86400.0
    duration_seconds = cast(
    func.avg(func.extract("epoch", models.Cycle.end_time - models.Cycle.start_time)),
    Float,
)

    results = db.query(models.Cycle.station_name, duration_seconds.label("average_cycle_seconds"), func.count(models.Cycle.id).label("completed_cycle_count")) \
                .filter(models.Cycle.end_time.isnot(None)) \
                .group_by(models.Cycle.station_name).all()

    return results

@router.post("/{cycle_id}/laps", response_model=schemas.LapRead)
def create_lap(cycle_id: int, lap: schemas.LapCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db_cycle = db.query(models.Cycle).filter(models.Cycle.id == cycle_id).first()
    if db_cycle is None:
        raise HTTPException(status_code=404, detail="Cycle not found")
    
    db_lap = models.Lap(cycle_id=cycle_id, recorded_at=datetime.now(timezone.utc), note=lap.note)
    db.add(db_lap)
    db.commit()
    db.refresh(db_lap)

    previous_lap = (
        db.query(models.Lap)
        .filter(models.Lap.cycle_id == cycle_id, models.Lap.id != db_lap.id)
        .order_by(models.Lap.recorded_at.desc())
        .first()
    )
    previous_time = previous_lap.recorded_at if previous_lap else db_cycle.start_time
    lap_count = db.query(models.Lap).filter(models.Lap.cycle_id == cycle_id).count()
    elapsed = (db_lap.recorded_at - previous_time).total_seconds()

    return schemas.LapRead(
        id=db_lap.id,
        cycle_id=db_lap.cycle_id,
        recorded_at=db_lap.recorded_at,
        note=db_lap.note,
        lap_number=lap_count,
        elapsed_since_previous_seconds=elapsed,
    )

@router.get("/{cycle_id}/laps", response_model=List[schemas.LapRead])
def list_laps(cycle_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user), limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0)):
    db_cycle = db.query(models.Cycle).filter(models.Cycle.id == cycle_id).first()
    if db_cycle is None:
        raise HTTPException(status_code=404, detail="Cycle not found")
    
    laps = db.query(models.Lap).filter(models.Lap.cycle_id == cycle_id).order_by(models.Lap.recorded_at).offset(offset).limit(limit).all()

    results = []
    previous_time = db_cycle.start_time
    for index, lap in enumerate(laps, start=1):
        elapsed = (lap.recorded_at - previous_time).total_seconds()
        results.append(schemas.LapRead(
            id=lap.id,
            cycle_id=lap.cycle_id,
            recorded_at=lap.recorded_at,
            note=lap.note,
            lap_number=index,
            elapsed_since_previous_seconds=elapsed
        ))
        previous_time = lap.recorded_at

    return results