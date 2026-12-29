from sqlalchemy import (MetaData, Table, Column, Integer, BigInteger, String, Float, Text,
                        UniqueConstraint, create_engine, select, insert, func, or_)
from sqlalchemy.exc import IntegrityError
import json


class Store:
    def __init__(self, url):
        options = {"connect_args": {"check_same_thread": False}} if url.startswith("sqlite") else {}
        self.engine = create_engine(url, pool_pre_ping=True, **options)
        self.meta = MetaData()
        self.readings = Table("readings", self.meta,
            Column("id", Integer, primary_key=True, autoincrement=True),
            Column("topic", String(120), nullable=False),
            Column("device_id", String(40), nullable=False, index=True),
            Column("run_id", String(128), nullable=False),
            Column("sequence", BigInteger, nullable=False),
            Column("timestamp", String(40), nullable=False, index=True),
            Column("payload", Text, nullable=False),
            Column("excursion_seconds", Float, nullable=False),
            UniqueConstraint("topic", "run_id", "sequence", name="uq_reading_identity"))
        self.events = Table("events", self.meta,
            Column("id", Integer, primary_key=True, autoincrement=True),
            Column("reading_id", Integer, nullable=False, index=True),
            Column("device_id", String(40), nullable=False),
            Column("timestamp", String(40), nullable=False, index=True),
            Column("kind", String(40), nullable=False))

    def initialize(self):
        self.meta.create_all(self.engine)

    def save(self, reading, events, seconds):
        data = reading.public()
        try:
            with self.engine.begin() as conn:
                result = conn.execute(insert(self.readings).values(
                    topic=reading.topic, device_id=reading.device_id, run_id=reading.run_id,
                    sequence=reading.sequence, timestamp=data["timestamp"],
                    payload=json.dumps(data), excursion_seconds=seconds))
                for kind in events:
                    conn.execute(insert(self.events).values(reading_id=result.inserted_primary_key[0],
                        device_id=reading.device_id, timestamp=data["timestamp"], kind=kind))
            return True
        except IntegrityError:
            return False

    def history(self, device=None, start=None, end=None, limit=2000):
        query = select(self.readings).order_by(self.readings.c.timestamp.desc()).limit(limit)
        if device:
            query = query.where(self.readings.c.device_id == device)
        if start:
            query = query.where(self.readings.c.timestamp >= start)
        if end:
            query = query.where(self.readings.c.timestamp <= end)
        with self.engine.connect() as conn:
            return [dict(json.loads(row.payload), excursion_seconds=row.excursion_seconds)
                    for row in conn.execute(query)]

    def event_history(self, device=None, limit=100):
        query = select(self.events).order_by(self.events.c.id.desc()).limit(limit)
        if device:
            query = query.where(self.events.c.device_id == device)
        with self.engine.connect() as conn:
            return [dict(row._mapping) for row in conn.execute(query)]

    def chart_history(self, device, start, max_points=1500):
        base = select(self.readings).where(self.readings.c.device_id == device,
                                           self.readings.c.timestamp >= start)
        with self.engine.connect() as conn:
            count = conn.scalar(select(func.count()).select_from(base.subquery()))
            if not count:
                return []
            stride = max(1, (count + max_points - 1) // max_points)
            ranked = base.add_columns(func.row_number().over(
                order_by=(self.readings.c.timestamp.desc(), self.readings.c.id.desc())
            ).label("rn")).subquery()
            query = select(ranked).where(or_(ranked.c.rn == 1, ranked.c.rn % stride == 0)).order_by(ranked.c.rn)
            return [json.loads(row.payload) for row in conn.execute(query)]
