"""Metadata extraction for photo and video files."""

from datetime import datetime
from typing import Any, Dict, Optional, Set, Tuple
from exiftool import ExifToolHelper

# File extensions for supported media types
IMAGE_EXTENSIONS: Set[str] = {
    ".jpg",
    ".jpeg",
    ".png",
    ".heif",
    ".heic",
    ".tiff",
    ".raw",
}
VIDEO_EXTENSIONS: Set[str] = {".mov", ".mp4", ".mpeg", ".avi", ".m4v"}
SUPPORTED_EXTENSIONS: Set[str] = IMAGE_EXTENSIONS | VIDEO_EXTENSIONS


class MetadataExtractor:
    """Extract metadata from photo and video files using ExifTool."""

    def __init__(self):
        """Initialize the metadata extractor."""
        pass

    def get_file_metadata(self, file_path: str) -> Dict[str, Any]:
        """
        Extract metadata from a file using ExifTool.

        Args:
            file_path: Path to the file

        Returns:
            Dictionary containing metadata
        """
        try:
            with ExifToolHelper() as et:
                metadata = et.get_metadata(file_path)[0]
                return metadata
        except Exception as e:
            print(f"Error reading metadata from {file_path}: {e}")
            return {}

    def get_file_type(self, metadata: Dict[str, Any]) -> str:
        """Get the file type from metadata."""
        return metadata.get("File:FileType", "").lower()

    def get_creation_date(self, metadata: Dict[str, Any]) -> Optional[datetime]:
        """
        Get creation date from metadata.

        Tries multiple fields in order of preference:
        1. EXIF:DateTimeOriginal (for photos)
        2. QuickTime:CreationDate (for videos)
        3. File:FileModifyDate (fallback)
        """
        date_fields = [
            "EXIF:DateTimeOriginal",
            "QuickTime:CreationDate",
            "File:FileModifyDate",
        ]

        for field in date_fields:
            date_str = metadata.get(field)
            if date_str:
                try:
                    # Handle different date formats
                    if field == "File:FileModifyDate":
                        timestamp = datetime.strptime(
                            date_str, "%Y:%m:%d %H:%M:%S%z")
                    else:
                        # Try common date formats
                        for fmt in [
                            "%Y:%m:%d %H:%M:%S",
                            "%Y-%m-%dT%H:%M:%S",
                            "%Y-%m-%d %H:%M:%S",
                        ]:
                            try:
                                timestamp = datetime.strptime(
                                    date_str.split("+")[0].split("Z")[0], fmt
                                )
                                break
                            except ValueError:
                                continue
                        else:
                            continue

                    return timestamp
                except (ValueError, TypeError):
                    continue

        return None

    def get_gps_coordinates(
        self, metadata: Dict[str, Any]
    ) -> Optional[Tuple[float, float]]:
        """
        Get GPS coordinates from metadata.

        Returns:
            Tuple of (latitude, longitude) or None if not found
        """
        # Try different GPS coordinate fields
        gps_coords = metadata.get("QuickTime:GPSCoordinates")
        if gps_coords:
            try:
                # Format might be "lat,lon"
                if "," in str(gps_coords):
                    lat_str, lon_str = str(gps_coords).split(",", 1)
                    return float(lat_str), float(lon_str)
            except (ValueError, TypeError):
                pass

        # Try composite GPS coordinates
        lat = metadata.get("Composite:GPSLatitude")
        lon = metadata.get("Composite:GPSLongitude")

        if lat is not None and lon is not None:
            try:
                return float(lat), float(lon)
            except (ValueError, TypeError):
                pass

        # Try individual GPS coordinates
        lat = metadata.get("GPS:GPSLatitude")
        lon = metadata.get("GPS:GPSLongitude")

        if lat is not None and lon is not None:
            try:
                return float(lat), float(lon)
            except (ValueError, TypeError):
                pass

        return None

    def is_image_file(self, file_type: str) -> bool:
        """Check if file is an image."""
        return file_type.lower().lstrip(".") in {
            ext.lstrip(".") for ext in IMAGE_EXTENSIONS
        }

    def is_video_file(self, file_type: str) -> bool:
        """Check if file is a video."""
        return file_type.lower().lstrip(".") in {
            ext.lstrip(".") for ext in VIDEO_EXTENSIONS
        }
