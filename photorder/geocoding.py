"""GPS reverse geocoding functionality."""

import re
import time
from typing import Optional, Tuple
from geopy.exc import GeocoderTimedOut, GeocoderUnavailable
from geopy.geocoders import Nominatim


class Geocoder:
    """Handle reverse geocoding of GPS coordinates to place names."""

    def __init__(self, user_agent: str = "photo-organizer", delay: float = 0.2):
        """
        Initialize the geocoder.

        Args:
            user_agent: User agent for Nominatim requests
            delay: Delay between requests to respect rate limits
        """
        self.geolocator = Nominatim(user_agent=user_agent)
        self.delay = delay
        self.last_request_time = 0

    def _clean_place_name(self, place_name: str) -> str:
        """
        Clean place name for filesystem compatibility.

        Args:
            place_name: Raw place name from geocoding

        Returns:
            Cleaned place name safe for filesystem use
        """
        if not place_name:
            return "Unknown"

        # Extract the most relevant part (usually city/town name)
        # Remove country codes and unnecessary details
        parts = place_name.split(",")

        # Try to find city/town name first
        for part in parts:
            part = part.strip()
            # Skip if it's just a country code or number
            if (
                len(part) > 2
                and not part.isdigit()
                and not re.match(r"^[A-Z]{2,3}$", part)
            ):
                # Clean for filesystem
                clean_name = re.sub(r"[^\w\s-]", "", part)
                clean_name = re.sub(r"\s+", "_", clean_name.strip())
                return clean_name if clean_name else "Unknown"

        # Fallback to first part
        clean_name = re.sub(r"[^\w\s-]", "", parts[0].strip())
        clean_name = re.sub(r"\s+", "_", clean_name)
        return clean_name if clean_name else "Unknown"

    def reverse_geocode(self, latitude: float, longitude: float) -> Optional[str]:
        """
        Convert GPS coordinates to a city name.

        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate

        Returns:
            City name or None if geocoding fails
        """
        # Rate limiting
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.delay:
            time.sleep(self.delay - time_since_last)

        try:
            location = self.geolocator.reverse(
                (latitude, longitude), exactly_one=True, addressdetails=True
            )
            self.last_request_time = time.time()

            if location and location.raw.get("address"):
                address = location.raw["address"]
                # Try to get city name in order of preference
                city = (
                    address.get("city")
                    or address.get("town")
                    or address.get("village")
                    or address.get("municipality")
                    or address.get("county")
                    or address.get("state")
                )

                if city:
                    return self._clean_place_name(city)

            return None

        except (GeocoderUnavailable, GeocoderTimedOut) as e:
            print(f"Geocoding service unavailable: {e}")
            return None
        except Exception as e:
            print(f"Error geocoding coordinates {latitude}, {longitude}: {e}")
            return None

    def get_place_name(self, coordinates: Tuple[float, float]) -> str:
        """
        Get place name from GPS coordinates.

        Args:
            coordinates: Tuple of (latitude, longitude)

        Returns:
            Place name or "Unknown" if geocoding fails
        """
        if not coordinates or len(coordinates) != 2:
            return "Unknown"

        place_name = self.reverse_geocode(coordinates[0], coordinates[1])
        return place_name if place_name else "Unknown"
