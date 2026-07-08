from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class BillingPromoCodes(BaseModel):
    code: str
    discount_amount: float
    expiry_date_dt: Optional[Any]=None
    max_uses: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadBillingPromoCodes(BaseModel):
    code: str
    discount_amount: float
    expiry_date_dt: Optional[Any]=None
    max_uses: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DriverVehicles(BaseModel):
    driver_user_id: Optional[Union[int, float]]=None
    make: str
    model: str
    year: int
    license_plate: str
    color: Optional[str]=None
    vehicle_category_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadDriverVehicles(BaseModel):
    driver_user_id: Optional[Union[int, float]]=None
    make: str
    model: str
    year: int
    license_plate: str
    color: Optional[str]=None
    vehicle_category_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FleetRideCategories(BaseModel):
    category_name: str
    base_fare: float
    per_km_rate: float
    per_min_rate: float
    created_at_dt: Optional[Any]=None


class ReadFleetRideCategories(BaseModel):
    category_name: str
    base_fare: float
    per_km_rate: float
    per_min_rate: float
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Payments(BaseModel):
    trip_id: Optional[Union[int, float]]=None
    amount: float
    status: str
    method: str
    receipt_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadPayments(BaseModel):
    trip_id: Optional[Union[int, float]]=None
    amount: float
    status: str
    method: str
    receipt_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: str
    phone: Optional[str]=None
    role: str
    profile_photo_url: Optional[str]=None
    average_rating_score: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: str
    phone: Optional[str]=None
    role: str
    profile_photo_url: Optional[str]=None
    average_rating_score: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Ratings(BaseModel):
    trip_id: Optional[Union[int, float]]=None
    rater_user_id: Optional[Union[int, float]]=None
    rated_user_id: Optional[Union[int, float]]=None
    score: int
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadRatings(BaseModel):
    trip_id: Optional[Union[int, float]]=None
    rater_user_id: Optional[Union[int, float]]=None
    rated_user_id: Optional[Union[int, float]]=None
    score: int
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SafetyIncidents(BaseModel):
    trip_id: Optional[Union[int, float]]=None
    reporter_user_id: Optional[Union[int, float]]=None
    incident_type: str
    description: Optional[str]=None
    resolved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSafetyIncidents(BaseModel):
    trip_id: Optional[Union[int, float]]=None
    reporter_user_id: Optional[Union[int, float]]=None
    incident_type: str
    description: Optional[str]=None
    resolved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Trips(BaseModel):
    passenger_id: Optional[Union[int, float]]=None
    driver_id: Optional[Union[int, float]]=None
    status: str
    ride_category: Optional[str]=None
    fare_amount: Optional[float]=None
    pickup_lat: Optional[float]=None
    pickup_long: Optional[float]=None
    dropoff_lat: Optional[float]=None
    dropoff_long: Optional[float]=None
    started_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadTrips(BaseModel):
    passenger_id: Optional[Union[int, float]]=None
    driver_id: Optional[Union[int, float]]=None
    status: str
    ride_category: Optional[str]=None
    fare_amount: Optional[float]=None
    pickup_lat: Optional[float]=None
    pickup_long: Optional[float]=None
    dropoff_lat: Optional[float]=None
    dropoff_long: Optional[float]=None
    started_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostDriverVehicles(BaseModel):
    driver_user_id: Optional[Union[int, float]]=None
    make: str = Field(..., max_length=50)
    model: str = Field(..., max_length=50)
    year: Union[int, float] = Field(...)
    license_plate: str = Field(..., max_length=20)
    color: Optional[str]=None
    vehicle_category_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDriverVehiclesId(BaseModel):
    id: str = Field(..., max_length=100)
    driver_user_id: Optional[Union[int, float]]=None
    make: str = Field(..., max_length=50)
    model: str = Field(..., max_length=50)
    year: Union[int, float] = Field(...)
    license_plate: str = Field(..., max_length=20)
    color: Optional[str]=None
    vehicle_category_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPayments(BaseModel):
    trip_id: Optional[Union[int, float]]=None
    amount: Any = Field(...)
    status: str = Field(..., max_length=50)
    method: str = Field(..., max_length=50)
    receipt_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPaymentsId(BaseModel):
    id: str = Field(..., max_length=100)
    trip_id: Optional[Union[int, float]]=None
    amount: Any = Field(...)
    status: str = Field(..., max_length=50)
    method: str = Field(..., max_length=50)
    receipt_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: str = Field(..., max_length=255)
    phone: Optional[str]=None
    role: str = Field(..., max_length=50)
    profile_photo_url: Optional[str]=None
    average_rating_score: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    full_name: str = Field(..., max_length=255)
    phone: Optional[str]=None
    role: str = Field(..., max_length=50)
    profile_photo_url: Optional[str]=None
    average_rating_score: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTrips(BaseModel):
    passenger_id: Optional[Union[int, float]]=None
    driver_id: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=50)
    ride_category: Optional[str]=None
    fare_amount: Optional[Any]=None
    pickup_lat: Optional[Any]=None
    pickup_long: Optional[Any]=None
    dropoff_lat: Optional[Any]=None
    dropoff_long: Optional[Any]=None
    started_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTripsId(BaseModel):
    id: str = Field(..., max_length=100)
    passenger_id: Optional[Union[int, float]]=None
    driver_id: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=50)
    ride_category: Optional[str]=None
    fare_amount: Optional[Any]=None
    pickup_lat: Optional[Any]=None
    pickup_long: Optional[Any]=None
    dropoff_lat: Optional[Any]=None
    dropoff_long: Optional[Any]=None
    started_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRatings(BaseModel):
    trip_id: Optional[Union[int, float]]=None
    rater_user_id: Optional[Union[int, float]]=None
    rated_user_id: Optional[Union[int, float]]=None
    score: Union[int, float] = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRatingsId(BaseModel):
    id: str = Field(..., max_length=100)
    trip_id: Optional[Union[int, float]]=None
    rater_user_id: Optional[Union[int, float]]=None
    rated_user_id: Optional[Union[int, float]]=None
    score: Union[int, float] = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSafetyIncidents(BaseModel):
    trip_id: Optional[Union[int, float]]=None
    reporter_user_id: Optional[Union[int, float]]=None
    incident_type: str = Field(..., max_length=50)
    description: Optional[str]=None
    resolved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFleetRideCategories(BaseModel):
    category_name: str = Field(..., max_length=50)
    base_fare: Any = Field(...)
    per_km_rate: Any = Field(...)
    per_min_rate: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFleetRideCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    category_name: str = Field(..., max_length=50)
    base_fare: Any = Field(...)
    per_km_rate: Any = Field(...)
    per_min_rate: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBillingPromoCodes(BaseModel):
    code: str = Field(..., max_length=50)
    discount_amount: Any = Field(...)
    expiry_date_dt: Optional[str]=None
    max_uses: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBillingPromoCodesId(BaseModel):
    id: str = Field(..., max_length=100)
    code: str = Field(..., max_length=50)
    discount_amount: Any = Field(...)
    expiry_date_dt: Optional[str]=None
    max_uses: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutSafetyIncidentsId(BaseModel):
    id: str = Field(..., max_length=100)
    trip_id: Optional[Union[int, float]]=None
    reporter_user_id: Optional[Union[int, float]]=None
    incident_type: str = Field(..., max_length=50)
    description: Optional[str]=None
    resolved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetDriverVehiclesIdQueryParams(BaseModel):
    """Query parameter validation for get_driver_vehicles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDriverVehiclesIdQueryParams(BaseModel):
    """Query parameter validation for delete_driver_vehicles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPaymentsIdQueryParams(BaseModel):
    """Query parameter validation for get_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePaymentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFleetRideCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_fleet_ride_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRatingsIdQueryParams(BaseModel):
    """Query parameter validation for get_ratings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTripsIdQueryParams(BaseModel):
    """Query parameter validation for get_trips_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTripsIdQueryParams(BaseModel):
    """Query parameter validation for delete_trips_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSafetyIncidentsIdQueryParams(BaseModel):
    """Query parameter validation for get_safety_incidents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFleetRideCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_fleet_ride_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBillingPromoCodesIdQueryParams(BaseModel):
    """Query parameter validation for get_billing_promo_codes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBillingPromoCodesIdQueryParams(BaseModel):
    """Query parameter validation for delete_billing_promo_codes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRatingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ratings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSafetyIncidentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_safety_incidents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
