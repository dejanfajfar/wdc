from importlib.metadata import PackageNotFoundError, version
from pathlib import Path


def app_version() -> str:
    # A source checkout has the version file, an installed package only has its metadata
    version_file = Path(__file__).resolve().parent.parent / 'version'

    if version_file.is_file():
        return version_file.read_text().strip()

    try:
        return version('wdc')
    except PackageNotFoundError:
        return 'unknown'
