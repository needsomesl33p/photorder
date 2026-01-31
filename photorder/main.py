"""Command-line interface for the photo organizer."""
import click
from pathlib import Path
from .organizer import FileOrganizer


@click.command()
@click.argument("source", type=click.Path(exists=True, file_okay=False, dir_okay=True))
@click.argument("destination", type=click.Path(file_okay=False, dir_okay=True))
@click.option("--dry-run", is_flag=True, help="Preview changes without actually moving files")
@click.option("--verbose", "-v", is_flag=True, help="Show detailed output")
def organize(source: str, destination: str, dry_run: bool, verbose: bool) -> None:
    """
    Organize photos and videos by date and GPS location.

    SOURCE: Directory containing photos and videos to organize
    DESTINATION: Directory where organized files will be placed

    Example:
        photorder /photos/source /photos/organized --dry-run
    """
    source_path = Path(source).resolve()
    destination_path = Path(destination).resolve()

    if dry_run:
        click.echo("DRY RUN - No files will be moved")

    click.echo(f"Source: {source_path}")
    click.echo(f"Destination: {destination_path}")
    click.echo()

    # Create organizer and run
    organizer = FileOrganizer(str(destination_path), dry_run=dry_run)

    try:
        organized_count = organizer.organize_directory(str(source_path))

        if dry_run:
            click.echo(f"Would organize {organized_count} files")
        else:
            click.echo(f"Successfully organized {organized_count} files")

    except Exception as e:
        click.echo(f"Error during organization: {e}", err=True)
        raise click.Abort()


@click.group()
@click.version_option()
def cli() -> None:
    """Photo Organizer - Organize iPhone photos by date and GPS location."""
    pass


# Add the organize command to the CLI
cli.add_command(organize, name="organize")


if __name__ == "__main__":
    cli()
