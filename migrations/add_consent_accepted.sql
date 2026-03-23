-- Migration: Añadir columna consent_accepted a la tabla users

ALTER TABLE users ADD COLUMN IF NOT EXISTS consent_accepted BOOLEAN NOT NULL DEFAULT FALSE;

