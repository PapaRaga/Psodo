# app/schemas/schemas_imports.py
from pydantic import BaseModel, EmailStr, ConfigDict, Field
from uuid import UUID
from typing import List, Optional, Annotated
from datetime import datetime, timezone
from datetime import date
from dataclasses import dataclass, field