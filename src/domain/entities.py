"""Domain entities. Encapsulation is demonstrated via private attrs + properties."""
from datetime import datetime, timezone
from typing import Any


class Sensor:
    """A physical or simulated sensor. Encapsulates its own state."""

    def __init__(self, sensor_id: str, sensor_type: str, location: str) -> None:
        self.__sensor_id = sensor_id
        self.__sensor_type = sensor_type
        self.__location = location
        self.__last_reading: float | None = None
        self.__last_updated: datetime | None = None

    @property
    def sensor_id(self) -> str:
        return self.__sensor_id

    @property
    def sensor_type(self) -> str:
        return self.__sensor_type

    @property
    def location(self) -> str:
        return self.__location

    @property
    def last_reading(self) -> float | None:
        return self.__last_reading

    def record_reading(self, value: float) -> None:
        if value is None:
            raise ValueError("Reading cannot be None")
        self.__last_reading = float(value)
        self.__last_updated = datetime.now(timezone.utc)

    def __repr__(self) -> str:
        return f"Sensor({self.__sensor_id}, {self.__sensor_type} @ {self.__location})"


class Crop:
    """A crop grown by a farmer, with a simple growth model."""

    def __init__(self, name: str, planting_date: datetime, ideal_moisture: float) -> None:
        self.__name = name
        self.__planting_date = planting_date
        self.__ideal_moisture = ideal_moisture

    @property
    def name(self) -> str:
        return self.__name

    @property
    def ideal_moisture(self) -> float:
        return self.__ideal_moisture

    @property
    def days_since_planting(self) -> int:
        return (datetime.now(timezone.utc) - self.__planting_date).days

    def __repr__(self) -> str:
        return f"Crop({self.__name}, {self.days_since_planting}d)"


class Farmer:
    """A SAAP user with role and contact preferences."""

    def __init__(self, farmer_id: str, name: str, email: str, phone: str) -> None:
        self.__farmer_id = farmer_id
        self.__name = name
        self.__email = email
        self.__phone = phone
        self.__crops: list[Crop] = []

    @property
    def farmer_id(self) -> str:
        return self.__farmer_id

    @property
    def name(self) -> str:
        return self.__name

    @property
    def email(self) -> str:
        return self.__email

    @property
    def phone(self) -> str:
        return self.__phone

    @property
    def crops(self) -> tuple[Crop, ...]:
        return tuple(self.__crops)

    def add_crop(self, crop: Crop) -> None:
        self.__crops.append(crop)

    def to_dict(self) -> dict[str, Any]:
        return {
            "farmer_id": self.__farmer_id,
            "name": self.__name,
            "email": self.__email,
            "phone": self.__phone,
            "crop_count": len(self.__crops),
        }

    def __repr__(self) -> str:
        return f"Farmer({self.__farmer_id}, {self.__name})"
