# Photo Organizer

A Python script to organize photos by date and GPS location into folder structures like `2025/02/Budapest`.

## Features

- **HEIF/HEIC Support**: Handles Apple HEIF image files with pillow-heif
- **Reverse Geocoding**: Converts GPS coordinates to actual place names (Budapest, Paris, etc.)
- **Smart Organization**: 
  - Files WITH GPS: `YYYY/MM/Place_Name/pictures` or `YYYY/MM/Place_Name/videos`
  - Files WITHOUT GPS: `YYYY/MM/pictures` or `YYYY/MM/videos` (date-only structure)
- **Multiple Formats**: JPG, JPEG, PNG, RAW, HEIF, HEIC, MOV, MPEG
- **Robust Metadata**: Extracts date taken from EXIF, with exiftool, falls back to file modification date
- **Dry Run Mode**: Preview changes before executing

## Installation

### Prerequisites

Install external dependencies via Homebrew:

```bash
brew install exiftool
```

### Install the Package

```bash
# Clone the repository
git clone <repository-url>
cd iphone_photorder

# Install with uv (recommended)
uv sync

# Or with pip
pip install -e .
```

## Usage

### Basic Usage

```bash
photorder organize /path/to/source /path/to/destination
```

### Dry Run (Preview)

```bash
photorder organize /path/to/source /path/to/destination --dry-run
```

### Example

```bash
# Preview what would happen
photorder organize ~/Photos/Source ~/Photos/Organized --dry-run

# Actually organize the files
photorder organize ~/Photos/Source ~/Photos/Organized
```

## Output Structure

The organizer creates folders like:

```
destination/
├── 2024/
│   ├── 11/
│   │   ├── New_York/
│   │   │   ├── pictures/
│   │   │   └── videos/
│   │   └── pictures/  # Files without GPS
│   └── 12/
│       ├── Budapest/
│       │   ├── pictures/
│       │   └── videos/
│       └── videos/    # Files without GPS
```

## Dependencies

- **PyExifTool**: Python wrapper for ExifTool
- **geopy**: Reverse geocoding for GPS coordinates to place names
- **click**: Command-line interface framework
- **pillow-heif**: HEIF/HEIC image support

## Configuration

The geocoding uses Nominatim (OpenStreetMap) service with built-in rate limiting (0.2 second delay between requests) to respect service limits.

## Notes

- Files are copied (not moved) to preserve originals
- Place names are cleaned for filesystem compatibility (spaces → underscores, special chars removed)
- Geocoding gracefully falls back to "Unknown" if service is unavailable
- Files with naming conflicts will be suffixed with `_1`, `_2`, etc.