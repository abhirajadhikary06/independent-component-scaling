-- Initial database setup for Independent Component Scaling research
-- Single shared database with shared schema (controlled experiment)

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Application role already created by docker-compose environment variables.
-- Tables are created by SQLAlchemy / Alembic on first application start.
