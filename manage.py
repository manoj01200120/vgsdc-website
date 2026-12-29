#!/usr/bin/env python
import os
import sys
from pathlib import Path


def main():
    # .env may name the settings module, so read it before Django starts.
    import environ

    environ.Env.read_env(Path(__file__).resolve().parent / ".env")
    if "test" in sys.argv[1:2]:
        os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings.test"
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
