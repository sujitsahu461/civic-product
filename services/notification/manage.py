#!/usr/bin/env python
import os
import sys
from pathlib import Path


def main():
    base_dir = Path(__file__).resolve().parent
    os.environ.setdefault("SERVICE_BASE_DIR", str(base_dir))
    os.environ.setdefault("SERVICE_NAME", "notification")
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    # Lets the service run from a checkout without installing the shared library.
    sys.path.insert(0, str(base_dir.parent / "common"))
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
