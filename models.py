from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class BillingPromoCodes(Base):
    __tablename__ = "billing_promo_codes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String)
    discount_amount = Column(Float)
    expiry_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    max_uses = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DriverVehicles(Base):
    __tablename__ = "driver_vehicles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    driver_user_id = Column(Integer, nullable=True)
    make = Column(String)
    model = Column(String)
    year = Column(Integer)
    license_plate = Column(String)
    color = Column(String, nullable=True)
    vehicle_category_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FleetRideCategories(Base):
    __tablename__ = "fleet_ride_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    category_name = Column(String)
    base_fare = Column(Float)
    per_km_rate = Column(Float)
    per_min_rate = Column(Float)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Payments(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    trip_id = Column(Integer, nullable=True)
    amount = Column(Float)
    status = Column(String)
    method = Column(String)
    receipt_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    full_name = Column(String)
    phone = Column(String, nullable=True)
    role = Column(String)
    profile_photo_url = Column(String, nullable=True)
    average_rating_score = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Ratings(Base):
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    trip_id = Column(Integer, nullable=True)
    rater_user_id = Column(Integer, nullable=True)
    rated_user_id = Column(Integer, nullable=True)
    score = Column(Integer)
    comment = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SafetyIncidents(Base):
    __tablename__ = "safety_incidents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    trip_id = Column(Integer, nullable=True)
    reporter_user_id = Column(Integer, nullable=True)
    incident_type = Column(String)
    description = Column(String, nullable=True)
    resolved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Trips(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, autoincrement=True)
    passenger_id = Column(Integer, nullable=True)
    driver_id = Column(Integer, nullable=True)
    status = Column(String)
    ride_category = Column(String, nullable=True)
    fare_amount = Column(Float, nullable=True)
    pickup_lat = Column(Float, nullable=True)
    pickup_long = Column(Float, nullable=True)
    dropoff_lat = Column(Float, nullable=True)
    dropoff_long = Column(Float, nullable=True)
    started_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


