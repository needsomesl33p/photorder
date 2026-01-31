"""File organization logic for photo and video files."""

import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple
from .geocoding import Geocoder
from .metadata import (
    SUPPORTED_EXTENSIONS,
    MetadataExtractor,
)


class FileOrganizer:
    """Organize files into date/place folder structure."""

    def __init__(self, destination: str, dry_run: bool = False):
        """
        Initialize the file organizer.

        Args:
            destination: Destination directory path
            dry_run: If True, only show what would be done without actually moving files
        """
        self.destination = Path(destination)
        self.dry_run = dry_run
        self.metadata_extractor = MetadataExtractor()
        self.geocoder = Geocoder()

    def get_target_folder(self, file_path: str) -> Tuple[Path, str]:
        """
        Determine the target folder for a file based on its metadata.

        Args:
            file_path: Path to the source file

        Returns:
            Tuple of (target_folder_path, relative_path_description)
        """
        # Extract metadata
        metadata = self.metadata_extractor.get_file_metadata(file_path)
        if not metadata:
            # Fallback to basic date-only structure
            file_mtime = os.path.getmtime(file_path)
            creation_date = datetime.fromtimestamp(file_mtime)
            return self._create_date_folder(creation_date, None, None, None)

        # Get creation date
        creation_date = self.metadata_extractor.get_creation_date(metadata)
        if not creation_date:
            # Fallback to file modification time
            file_mtime = os.path.getmtime(file_path)
            creation_date = datetime.fromtimestamp(file_mtime)

        # Get file type
        file_type = self.metadata_extractor.get_file_type(metadata)
        is_image = self.metadata_extractor.is_image_file(file_type)
        is_video = self.metadata_extractor.is_video_file(file_type)

        # Get GPS coordinates
        gps_coords = self.metadata_extractor.get_gps_coordinates(metadata)
        place_name = None

        if gps_coords:
            place_name = self.geocoder.get_place_name(gps_coords)

        return self._create_date_folder(creation_date, place_name, is_image, is_video)

    def _create_date_folder(
        self,
        creation_date: datetime,
        place_name: Optional[str],
        is_image: Optional[bool],
        is_video: Optional[bool],
    ) -> Tuple[Path, str]:
        """
        Create the target folder path based on date and place.

        Args:
            creation_date: Date the file was created
            place_name: Optional place name from GPS
            is_image: Whether file is an image
            is_video: Whether file is a video

        Returns:
            Tuple of (target_folder_path, relative_path_description)
        """
        year = creation_date.year
        month = f"{creation_date.month:02d}"

        # Build base path: YYYY/MM/
        base_path = self.destination / str(year) / month

        # Add place name if available
        if place_name:
            base_path = base_path / place_name

        # Add subfolder for file type
        if is_image:
            base_path = base_path / "pictures"
        elif is_video:
            base_path = base_path / "videos"

        # Create relative path description
        relative_parts = [str(year), month]
        if place_name:
            relative_parts.append(place_name)
        if is_image:
            relative_parts.append("pictures")
        elif is_video:
            relative_parts.append("videos")

        relative_path = "/".join(relative_parts)

        return base_path, relative_path

    def organize_file(self, file_path: str) -> bool:
        """
        Organize a single file into the appropriate folder.

        Args:
            file_path: Path to the file to organize

        Returns:
            True if successful, False otherwise
        """
        try:
            source_path = Path(file_path)
            if not source_path.exists():
                print(f"File not found: {file_path}")
                return False

            target_folder, relative_path = self.get_target_folder(file_path)

            # Create target directory
            if not self.dry_run:
                target_folder.mkdir(parents=True, exist_ok=True)

            # Determine target file path
            target_file = target_folder / source_path.name

            # Handle name conflicts
            counter = 1
            original_target = target_file
            while target_file.exists() and not self.dry_run:
                stem = original_target.stem
                suffix = original_target.suffix
                target_file = target_folder / f"{stem}_{counter}{suffix}"
                counter += 1

            # Move file
            if self.dry_run:
                print(f"Would move: {source_path.name}")
                print(f"  To: {relative_path}/{target_file.name}")
                return True
            else:
                shutil.move(str(source_path), target_file)
                print(f"Moved: {source_path.name}")
                print(f"  To: {relative_path}/{target_file.name}")
                return True

        except Exception as e:
            print(f"Error organizing {file_path}: {e}")
            return False

    def organize_directory(self, source_dir: str) -> int:
        """
        Organize all media files in a directory.

        Args:
            source_dir: Directory containing files to organize

        Returns:
            Number of files successfully organized
        """
        source_path = Path(source_dir)
        if not source_path.exists() or not source_path.is_dir():
            print(f"Source directory not found: {source_dir}")
            return 0

        # Use shared extension constants
        supported_extensions = SUPPORTED_EXTENSIONS

        successful_count = 0

        print(f"Scanning directory: {source_dir}")
        print(f"Destination: {self.destination}")
        print()

        for file_path in source_path.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
                if self.organize_file(str(file_path)):
                    successful_count += 1
                print()  # Add spacing between files

        return successful_count
