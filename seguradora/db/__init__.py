"""Database helpers for the seguradora application.

This subpackage contains modules responsible for configuring connections
and sessions to both the relational (MySQL) and document (MongoDB)
databases used by the system.  To customise database connection
parameters, set the following environment variables prior to running
the application:

Relational (MySQL)
------------------

``MYSQL_USER``
    Username with privileges to create and modify the seguradora
    database.  Defaults to ``root``.

``MYSQL_PASSWORD``
    Password for the MySQL user.  Defaults to an empty string.

``MYSQL_HOST``
    Hostname where the MySQL server is listening (e.g. ``localhost``).
    Defaults to ``localhost``.

``MYSQL_PORT``
    Port where the MySQL server is listening.  Defaults to ``3306``.

``MYSQL_DB``
    Name of the database schema used by the application.  Defaults
    to ``seguradora``.

``MYSQL_URL``
    Full SQLAlchemy URL for connecting to the relational database.
    If provided, it overrides the parameters above.  For example,
    ``MYSQL_URL=mysql+pymysql://user:pass@localhost:3306/seguradora``.

Document (MongoDB)
-------------------

``MONGO_URI``
    MongoDB connection URI.  Defaults to ``mongodb://localhost:27017``.

``MONGO_DB``
    Name of the MongoDB database used by the application.
    Defaults to ``seguradora``.
"""

from . import mysql  # noqa: F401
from . import mongo  # noqa: F401

__all__ = ["mysql", "mongo"]