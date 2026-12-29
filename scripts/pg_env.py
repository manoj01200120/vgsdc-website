"""Print PG* variables for the database address in the variable named by argv[1].

Keeps the password out of command lines, where other users could see it.
"""

import shlex
import sys
from pathlib import Path

import environ

environ.Env.read_env(Path(__file__).resolve().parent.parent / ".env")
database = environ.Env().db(sys.argv[1])
names = {
    "HOST": "PGHOST",
    "PORT": "PGPORT",
    "USER": "PGUSER",
    "PASSWORD": "PGPASSWORD",
    "NAME": "PGDATABASE",
}
for key, name in names.items():
    if database.get(key):
        print(f"export {name}={shlex.quote(str(database[key]))}")
