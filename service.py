from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_driver_vehicles(
    request: Request,
    db: Session,
):

    query = db.query(models.DriverVehicles)

    driver_vehicles_all = query.all()
    driver_vehicles_all = (
        [new_data.to_dict() for new_data in driver_vehicles_all]
        if driver_vehicles_all
        else driver_vehicles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_vehicles_all": driver_vehicles_all},
    }
    return res


async def get_driver_vehicles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DriverVehicles)
    query = query.filter(and_(models.DriverVehicles.id == id))

    driver_vehicles_one = query.first()

    driver_vehicles_one = (
        (
            driver_vehicles_one.to_dict()
            if hasattr(driver_vehicles_one, "to_dict")
            else vars(driver_vehicles_one)
        )
        if driver_vehicles_one
        else driver_vehicles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_vehicles_one": driver_vehicles_one},
    }
    return res


async def post_driver_vehicles(
    request: Request,
    db: Session,
    raw_data: schemas.PostDriverVehicles,
):
    driver_user_id: Union[int, float] = raw_data.driver_user_id
    make: str = raw_data.make
    model: str = raw_data.model
    year: Union[int, float] = raw_data.year
    license_plate: str = raw_data.license_plate
    color: str = raw_data.color
    vehicle_category_id: Union[int, float] = raw_data.vehicle_category_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "make": make,
        "year": year,
        "color": color,
        "model": model,
        "created_at_dt": created_at_dt,
        "license_plate": license_plate,
        "driver_user_id": driver_user_id,
        "vehicle_category_id": vehicle_category_id,
    }
    new_driver_vehicles = models.DriverVehicles(**record_to_be_added)
    db.add(new_driver_vehicles)
    db.commit()
    db.refresh(new_driver_vehicles)
    driver_vehicles_inserted_record = new_driver_vehicles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_vehicles_inserted_record": driver_vehicles_inserted_record},
    }
    return res


async def put_driver_vehicles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDriverVehiclesId,
):
    id: str = raw_data.id
    driver_user_id: Union[int, float] = raw_data.driver_user_id
    make: str = raw_data.make
    model: str = raw_data.model
    year: Union[int, float] = raw_data.year
    license_plate: str = raw_data.license_plate
    color: str = raw_data.color
    vehicle_category_id: Union[int, float] = raw_data.vehicle_category_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DriverVehicles)
    query = query.filter(and_(models.DriverVehicles.id == id))
    driver_vehicles_edited_record = query.first()

    if driver_vehicles_edited_record:
        for key, value in {
            "id": id,
            "make": make,
            "year": year,
            "color": color,
            "model": model,
            "created_at_dt": created_at_dt,
            "license_plate": license_plate,
            "driver_user_id": driver_user_id,
            "vehicle_category_id": vehicle_category_id,
        }.items():
            setattr(driver_vehicles_edited_record, key, value)

        db.commit()

        db.refresh(driver_vehicles_edited_record)

        driver_vehicles_edited_record = (
            driver_vehicles_edited_record.to_dict()
            if hasattr(driver_vehicles_edited_record, "to_dict")
            else vars(driver_vehicles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_vehicles_edited_record": driver_vehicles_edited_record},
    }
    return res


async def delete_driver_vehicles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DriverVehicles)
    query = query.filter(and_(models.DriverVehicles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        driver_vehicles_deleted = record_to_delete.to_dict()
    else:
        driver_vehicles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_vehicles_deleted": driver_vehicles_deleted},
    }
    return res


async def get_payments(
    request: Request,
    db: Session,
):

    query = db.query(models.Payments)

    payments_all = query.all()
    payments_all = (
        [new_data.to_dict() for new_data in payments_all]
        if payments_all
        else payments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_all": payments_all},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    payments_one = query.first()

    payments_one = (
        (
            payments_one.to_dict()
            if hasattr(payments_one, "to_dict")
            else vars(payments_one)
        )
        if payments_one
        else payments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_one": payments_one},
    }
    return res


async def post_payments(
    request: Request,
    db: Session,
    raw_data: schemas.PostPayments,
):
    trip_id: Union[int, float] = raw_data.trip_id
    amount: float = raw_data.amount
    status: str = raw_data.status
    method: str = raw_data.method
    receipt_url: str = raw_data.receipt_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "amount": amount,
        "method": method,
        "status": status,
        "trip_id": trip_id,
        "receipt_url": receipt_url,
        "created_at_dt": created_at_dt,
    }
    new_payments = models.Payments(**record_to_be_added)
    db.add(new_payments)
    db.commit()
    db.refresh(new_payments)
    payments_inserted_record = new_payments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_inserted_record": payments_inserted_record},
    }
    return res


async def put_payments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPaymentsId,
):
    id: str = raw_data.id
    trip_id: Union[int, float] = raw_data.trip_id
    amount: float = raw_data.amount
    status: str = raw_data.status
    method: str = raw_data.method
    receipt_url: str = raw_data.receipt_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))
    payments_edited_record = query.first()

    if payments_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "method": method,
            "status": status,
            "trip_id": trip_id,
            "receipt_url": receipt_url,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(payments_edited_record, key, value)

        db.commit()

        db.refresh(payments_edited_record)

        payments_edited_record = (
            payments_edited_record.to_dict()
            if hasattr(payments_edited_record, "to_dict")
            else vars(payments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_edited_record": payments_edited_record},
    }
    return res


async def delete_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        payments_deleted = record_to_delete.to_dict()
    else:
        payments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_deleted": payments_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJwYW5keWFtYW5pc2g0MThAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiY2Q3YTNmODA1Zjk3NGIxOWE3OGY3MzlhYzE2ZmJlYmMiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiTUFOSVNIUEFORFlBIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg0MDk4MjI1LCAiZXhwaXJ5X3RpbWUiOiAxNzg0MDk4MjI1fVeYU3FLX459yfaLToF0x8tzci43NV3A1mt50Zdr9wibGYWh0z06htWoCmvYI6nBrzRC_783IgwKiYtBdLZbdwA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_a3c97443cfc8461ba314b2bb723691d3",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    role: str = raw_data.role
    profile_photo_url: str = raw_data.profile_photo_url
    average_rating_score: float = raw_data.average_rating_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "phone": phone,
        "user_id": user_id,
        "full_name": full_name,
        "created_at_dt": created_at_dt,
        "profile_photo_url": profile_photo_url,
        "average_rating_score": average_rating_score,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    role: str = raw_data.role
    profile_photo_url: str = raw_data.profile_photo_url
    average_rating_score: float = raw_data.average_rating_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "phone": phone,
            "user_id": user_id,
            "full_name": full_name,
            "created_at_dt": created_at_dt,
            "profile_photo_url": profile_photo_url,
            "average_rating_score": average_rating_score,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_ratings(
    request: Request,
    db: Session,
):

    query = db.query(models.Ratings)

    ratings_all = query.all()
    ratings_all = (
        [new_data.to_dict() for new_data in ratings_all] if ratings_all else ratings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ratings_all": ratings_all},
    }
    return res


async def get_fleet_ride_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.FleetRideCategories)

    fleet_ride_categories_all = query.all()
    fleet_ride_categories_all = (
        [new_data.to_dict() for new_data in fleet_ride_categories_all]
        if fleet_ride_categories_all
        else fleet_ride_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fleet_ride_categories_all": fleet_ride_categories_all},
    }
    return res


async def get_fleet_ride_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FleetRideCategories)
    query = query.filter(and_(models.FleetRideCategories.id == id))

    fleet_ride_categories_one = query.first()

    fleet_ride_categories_one = (
        (
            fleet_ride_categories_one.to_dict()
            if hasattr(fleet_ride_categories_one, "to_dict")
            else vars(fleet_ride_categories_one)
        )
        if fleet_ride_categories_one
        else fleet_ride_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fleet_ride_categories_one": fleet_ride_categories_one},
    }
    return res


async def get_billing_promo_codes(
    request: Request,
    db: Session,
):

    query = db.query(models.BillingPromoCodes)

    billing_promo_codes_all = query.all()
    billing_promo_codes_all = (
        [new_data.to_dict() for new_data in billing_promo_codes_all]
        if billing_promo_codes_all
        else billing_promo_codes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"billing_promo_codes_all": billing_promo_codes_all},
    }
    return res


async def get_ratings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Ratings)
    query = query.filter(and_(models.Ratings.id == id))

    ratings_one = query.first()

    ratings_one = (
        (
            ratings_one.to_dict()
            if hasattr(ratings_one, "to_dict")
            else vars(ratings_one)
        )
        if ratings_one
        else ratings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ratings_one": ratings_one},
    }
    return res


async def get_trips(
    request: Request,
    db: Session,
):

    query = db.query(models.Trips)

    trips_all = query.all()
    trips_all = (
        [new_data.to_dict() for new_data in trips_all] if trips_all else trips_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_all": trips_all},
    }
    return res


async def get_trips_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Trips)
    query = query.filter(and_(models.Trips.id == id))

    trips_one = query.first()

    trips_one = (
        (trips_one.to_dict() if hasattr(trips_one, "to_dict") else vars(trips_one))
        if trips_one
        else trips_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_one": trips_one},
    }
    return res


async def post_trips(
    request: Request,
    db: Session,
    raw_data: schemas.PostTrips,
):
    passenger_id: Union[int, float] = raw_data.passenger_id
    driver_id: Union[int, float] = raw_data.driver_id
    status: str = raw_data.status
    ride_category: str = raw_data.ride_category
    fare_amount: float = raw_data.fare_amount
    pickup_lat: float = raw_data.pickup_lat
    pickup_long: float = raw_data.pickup_long
    dropoff_lat: float = raw_data.dropoff_lat
    dropoff_long: float = raw_data.dropoff_long
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "driver_id": driver_id,
        "pickup_lat": pickup_lat,
        "dropoff_lat": dropoff_lat,
        "fare_amount": fare_amount,
        "pickup_long": pickup_long,
        "dropoff_long": dropoff_long,
        "passenger_id": passenger_id,
        "created_at_dt": created_at_dt,
        "ride_category": ride_category,
        "started_at_dt": started_at_dt,
        "completed_at_dt": completed_at_dt,
    }
    new_trips = models.Trips(**record_to_be_added)
    db.add(new_trips)
    db.commit()
    db.refresh(new_trips)
    trips_inserted_record = new_trips.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_inserted_record": trips_inserted_record},
    }
    return res


async def put_trips_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTripsId,
):
    id: str = raw_data.id
    passenger_id: Union[int, float] = raw_data.passenger_id
    driver_id: Union[int, float] = raw_data.driver_id
    status: str = raw_data.status
    ride_category: str = raw_data.ride_category
    fare_amount: float = raw_data.fare_amount
    pickup_lat: float = raw_data.pickup_lat
    pickup_long: float = raw_data.pickup_long
    dropoff_lat: float = raw_data.dropoff_lat
    dropoff_long: float = raw_data.dropoff_long
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Trips)
    query = query.filter(and_(models.Trips.id == id))
    trips_edited_record = query.first()

    if trips_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "driver_id": driver_id,
            "pickup_lat": pickup_lat,
            "dropoff_lat": dropoff_lat,
            "fare_amount": fare_amount,
            "pickup_long": pickup_long,
            "dropoff_long": dropoff_long,
            "passenger_id": passenger_id,
            "created_at_dt": created_at_dt,
            "ride_category": ride_category,
            "started_at_dt": started_at_dt,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(trips_edited_record, key, value)

        db.commit()

        db.refresh(trips_edited_record)

        trips_edited_record = (
            trips_edited_record.to_dict()
            if hasattr(trips_edited_record, "to_dict")
            else vars(trips_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_edited_record": trips_edited_record},
    }
    return res


async def delete_trips_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Trips)
    query = query.filter(and_(models.Trips.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        trips_deleted = record_to_delete.to_dict()
    else:
        trips_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_deleted": trips_deleted},
    }
    return res


async def post_ratings(
    request: Request,
    db: Session,
    raw_data: schemas.PostRatings,
):
    trip_id: Union[int, float] = raw_data.trip_id
    rater_user_id: Union[int, float] = raw_data.rater_user_id
    rated_user_id: Union[int, float] = raw_data.rated_user_id
    score: Union[int, float] = raw_data.score
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "score": score,
        "comment": comment,
        "trip_id": trip_id,
        "created_at_dt": created_at_dt,
        "rated_user_id": rated_user_id,
        "rater_user_id": rater_user_id,
    }
    new_ratings = models.Ratings(**record_to_be_added)
    db.add(new_ratings)
    db.commit()
    db.refresh(new_ratings)
    ratings_inserted_record = new_ratings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ratings_inserted_record": ratings_inserted_record},
    }
    return res


async def get_safety_incidents(
    request: Request,
    db: Session,
):

    query = db.query(models.SafetyIncidents)

    safety_incidents_all = query.all()
    safety_incidents_all = (
        [new_data.to_dict() for new_data in safety_incidents_all]
        if safety_incidents_all
        else safety_incidents_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"safety_incidents_all": safety_incidents_all},
    }
    return res


async def get_safety_incidents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SafetyIncidents)
    query = query.filter(and_(models.SafetyIncidents.id == id))

    safety_incidents_one = query.first()

    safety_incidents_one = (
        (
            safety_incidents_one.to_dict()
            if hasattr(safety_incidents_one, "to_dict")
            else vars(safety_incidents_one)
        )
        if safety_incidents_one
        else safety_incidents_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"safety_incidents_one": safety_incidents_one},
    }
    return res


async def put_ratings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRatingsId,
):
    id: str = raw_data.id
    trip_id: Union[int, float] = raw_data.trip_id
    rater_user_id: Union[int, float] = raw_data.rater_user_id
    rated_user_id: Union[int, float] = raw_data.rated_user_id
    score: Union[int, float] = raw_data.score
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Ratings)
    query = query.filter(and_(models.Ratings.id == id))
    ratings_edited_record = query.first()

    if ratings_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "comment": comment,
            "trip_id": trip_id,
            "created_at_dt": created_at_dt,
            "rated_user_id": rated_user_id,
            "rater_user_id": rater_user_id,
        }.items():
            setattr(ratings_edited_record, key, value)

        db.commit()

        db.refresh(ratings_edited_record)

        ratings_edited_record = (
            ratings_edited_record.to_dict()
            if hasattr(ratings_edited_record, "to_dict")
            else vars(ratings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ratings_edited_record": ratings_edited_record},
    }
    return res


async def post_safety_incidents(
    request: Request,
    db: Session,
    raw_data: schemas.PostSafetyIncidents,
):
    trip_id: Union[int, float] = raw_data.trip_id
    reporter_user_id: Union[int, float] = raw_data.reporter_user_id
    incident_type: str = raw_data.incident_type
    description: str = raw_data.description
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "trip_id": trip_id,
        "description": description,
        "created_at_dt": created_at_dt,
        "incident_type": incident_type,
        "resolved_at_dt": resolved_at_dt,
        "reporter_user_id": reporter_user_id,
    }
    new_safety_incidents = models.SafetyIncidents(**record_to_be_added)
    db.add(new_safety_incidents)
    db.commit()
    db.refresh(new_safety_incidents)
    safety_incidents_inserted_record = new_safety_incidents.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"safety_incidents_inserted_record": safety_incidents_inserted_record},
    }
    return res


async def post_fleet_ride_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostFleetRideCategories,
):
    category_name: str = raw_data.category_name
    base_fare: float = raw_data.base_fare
    per_km_rate: float = raw_data.per_km_rate
    per_min_rate: float = raw_data.per_min_rate
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "base_fare": base_fare,
        "per_km_rate": per_km_rate,
        "per_min_rate": per_min_rate,
        "category_name": category_name,
        "created_at_dt": created_at_dt,
    }
    new_fleet_ride_categories = models.FleetRideCategories(**record_to_be_added)
    db.add(new_fleet_ride_categories)
    db.commit()
    db.refresh(new_fleet_ride_categories)
    fleet_ride_categories_inserted_record = new_fleet_ride_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "fleet_ride_categories_inserted_record": fleet_ride_categories_inserted_record
        },
    }
    return res


async def put_fleet_ride_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFleetRideCategoriesId,
):
    id: str = raw_data.id
    category_name: str = raw_data.category_name
    base_fare: float = raw_data.base_fare
    per_km_rate: float = raw_data.per_km_rate
    per_min_rate: float = raw_data.per_min_rate
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.FleetRideCategories)
    query = query.filter(and_(models.FleetRideCategories.id == id))
    fleet_ride_categories_edited_record = query.first()

    if fleet_ride_categories_edited_record:
        for key, value in {
            "id": id,
            "base_fare": base_fare,
            "per_km_rate": per_km_rate,
            "per_min_rate": per_min_rate,
            "category_name": category_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(fleet_ride_categories_edited_record, key, value)

        db.commit()

        db.refresh(fleet_ride_categories_edited_record)

        fleet_ride_categories_edited_record = (
            fleet_ride_categories_edited_record.to_dict()
            if hasattr(fleet_ride_categories_edited_record, "to_dict")
            else vars(fleet_ride_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "fleet_ride_categories_edited_record": fleet_ride_categories_edited_record
        },
    }
    return res


async def delete_fleet_ride_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FleetRideCategories)
    query = query.filter(and_(models.FleetRideCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        fleet_ride_categories_deleted = record_to_delete.to_dict()
    else:
        fleet_ride_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fleet_ride_categories_deleted": fleet_ride_categories_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """1Yii8fdEjEh7bTXKxs3XVIyXgX6op7liGK5CzsDj-mU="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_billing_promo_codes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BillingPromoCodes)
    query = query.filter(and_(models.BillingPromoCodes.id == id))

    billing_promo_codes_one = query.first()

    billing_promo_codes_one = (
        (
            billing_promo_codes_one.to_dict()
            if hasattr(billing_promo_codes_one, "to_dict")
            else vars(billing_promo_codes_one)
        )
        if billing_promo_codes_one
        else billing_promo_codes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"billing_promo_codes_one": billing_promo_codes_one},
    }
    return res


async def post_billing_promo_codes(
    request: Request,
    db: Session,
    raw_data: schemas.PostBillingPromoCodes,
):
    code: str = raw_data.code
    discount_amount: float = raw_data.discount_amount
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    max_uses: Union[int, float] = raw_data.max_uses
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "code": code,
        "max_uses": max_uses,
        "created_at_dt": created_at_dt,
        "expiry_date_dt": expiry_date_dt,
        "discount_amount": discount_amount,
    }
    new_billing_promo_codes = models.BillingPromoCodes(**record_to_be_added)
    db.add(new_billing_promo_codes)
    db.commit()
    db.refresh(new_billing_promo_codes)
    billing_promo_codes_inserted_record = new_billing_promo_codes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "billing_promo_codes_inserted_record": billing_promo_codes_inserted_record
        },
    }
    return res


async def put_billing_promo_codes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBillingPromoCodesId,
):
    id: str = raw_data.id
    code: str = raw_data.code
    discount_amount: float = raw_data.discount_amount
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    max_uses: Union[int, float] = raw_data.max_uses
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BillingPromoCodes)
    query = query.filter(and_(models.BillingPromoCodes.id == id))
    billing_promo_codes_edited_record = query.first()

    if billing_promo_codes_edited_record:
        for key, value in {
            "id": id,
            "code": code,
            "max_uses": max_uses,
            "created_at_dt": created_at_dt,
            "expiry_date_dt": expiry_date_dt,
            "discount_amount": discount_amount,
        }.items():
            setattr(billing_promo_codes_edited_record, key, value)

        db.commit()

        db.refresh(billing_promo_codes_edited_record)

        billing_promo_codes_edited_record = (
            billing_promo_codes_edited_record.to_dict()
            if hasattr(billing_promo_codes_edited_record, "to_dict")
            else vars(billing_promo_codes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "billing_promo_codes_edited_record": billing_promo_codes_edited_record
        },
    }
    return res


async def delete_billing_promo_codes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BillingPromoCodes)
    query = query.filter(and_(models.BillingPromoCodes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        billing_promo_codes_deleted = record_to_delete.to_dict()
    else:
        billing_promo_codes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"billing_promo_codes_deleted": billing_promo_codes_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """1Yii8fdEjEh7bTXKxs3XVIyXgX6op7liGK5CzsDj-mU="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def delete_ratings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Ratings)
    query = query.filter(and_(models.Ratings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ratings_deleted = record_to_delete.to_dict()
    else:
        ratings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ratings_deleted": ratings_deleted},
    }
    return res


async def put_safety_incidents_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSafetyIncidentsId,
):
    id: str = raw_data.id
    trip_id: Union[int, float] = raw_data.trip_id
    reporter_user_id: Union[int, float] = raw_data.reporter_user_id
    incident_type: str = raw_data.incident_type
    description: str = raw_data.description
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SafetyIncidents)
    query = query.filter(and_(models.SafetyIncidents.id == id))
    safety_incidents_edited_record = query.first()

    if safety_incidents_edited_record:
        for key, value in {
            "id": id,
            "trip_id": trip_id,
            "description": description,
            "created_at_dt": created_at_dt,
            "incident_type": incident_type,
            "resolved_at_dt": resolved_at_dt,
            "reporter_user_id": reporter_user_id,
        }.items():
            setattr(safety_incidents_edited_record, key, value)

        db.commit()

        db.refresh(safety_incidents_edited_record)

        safety_incidents_edited_record = (
            safety_incidents_edited_record.to_dict()
            if hasattr(safety_incidents_edited_record, "to_dict")
            else vars(safety_incidents_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"safety_incidents_edited_record": safety_incidents_edited_record},
    }
    return res


async def delete_safety_incidents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SafetyIncidents)
    query = query.filter(and_(models.SafetyIncidents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        safety_incidents_deleted = record_to_delete.to_dict()
    else:
        safety_incidents_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"safety_incidents_deleted": safety_incidents_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """1Yii8fdEjEh7bTXKxs3XVIyXgX6op7liGK5CzsDj-mU=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
