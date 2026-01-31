# Photo Organizer

A Python3 script to organize photos by date and GPS location into folder structures like `2025/02/Budapest`.

## Features

- **HEIF/HEIC Support**: Handles Apple HEIF image files with pillow-heif
- **Reverse Geocoding**: Converts GPS coordinates to actual place names (Budapest, Paris, etc.)
- **Smart Organization**: 
  - Files WITH GPS: `YYYY/MM/Place_Name`
  - Files WITHOUT GPS: `YYYY/MM/` (date-only structure)
  - Based on filetype it creates `videos` and `pictures` folders inside the above folders
- **Multiple Formats**: JPG, JPEG, PNG, RAW, HEIF, HEIC, MOV, MPEG
- **Robust Metadata**: Extracts date taken from EXIF, with exiftool, falls back to file modification date
- **Dry Run Mode**: Preview changes before executing

## Initial working code for exif reading

Use this working code to implement the metadata extraction:

```
from datetime import datetime as dt
from exiftool import ExifToolHelper
with ExifToolHelper() as et:
    metadata = et.get_metadata("IMG_3282.MOV")[0]
    filetype = metadata.get("File:FileType")
    creation_date = metadata.get("File:FileModifyDate")
    timestamp = dt.strptime(creation_date, "%Y:%m:%d %H:%M:%S%z")
    year = timestamp.year
    month = timestamp.month
    gps_coords = metadata.get("QuickTime:GPSCoordinates")
    lat = metadata.get("Composite:GPSLatitude")
    lon = metadata.get("Composite:GPSLongitude")
```

## Example Output

```
Source: /photos/source
Destination: /photos/organized

Processing: IMG_5678.heic
  GPS location found: Budapest
  Moved to: /destination/2024/12/Budapest/IMG_5678.heic

Processing: IMG_9012.jpg
  GPS location found: New_York
  Moved to: /destination/2024/11/New_York/IMG_9012.jpg
```

## Dependencies
- **PyExifTool**
- **geopy**: Reverse geocoding for GPS coordinates to place names

### External Dependencies

Install it via brew:
- **exiftool**: Image processing and EXIF data extraction

## Notes

- Reverse geocoding uses Nominatim (OpenStreetMap) service with rate limiting, so use 0.2 second sleep between the requests
- Files are copied (not moved) to preserve originals
- Place names are cleaned for filesystem compatibility (spaces → underscores, special chars removed)
- Geocoding gracefully falls back to coordinate names if service is unavailable