# app/services/service_imports.py
import uuid
import re
import bcrypt
from app.utils.status_codes import *
import requests
import jwt
import json, httpx, asyncio
from pydantic import BaseModel
from jwt.exceptions import InvalidTokenError, ExpiredSignatureError
from starlette.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from sqlalchemy.exc import IntegrityError, NoResultFound
from fastapi import Depends, HTTPException, FastAPI, status, Response, Cookie, Header, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from app.utils.db import get_db 
from app.models.user import User
from app.models.patient import Patient
from app.models.report import Report
from app.models.input import Input
from app.models.generation_status import GenerationStatus
from app.models.custom_report_format import CustomReportFormat
from app.models.elevation_request import ElevationRequest
from app.models.admin_elevation import AdminElevation
from app.models.organisation import Organisation
from app.models.user_group import UserGroup
from app.schemas.user import UserCreate, UserResponse
from app.schemas.patient import PatientCreate, PatientResponse, PatientUpdate
from app.schemas.report import ReportCreate, ReportResponse
from app.schemas.input import InputCreate, InputResponse
from app.schemas.generation_status import GenerationStatusResponse, CreateGenerationStatus
from app.schemas.authentication import UserSchema, Token
from app.schemas.custom_report_format import CustomReportFormatCreate, CustomReportFormatResponse, CustomReportFormatUpdate
from app.schemas.elevationrequest import ElevationRequestBody
from app.schemas.user_group import UserGroupCreate, UserGroupResponse
from uuid import UUID
from datetime import datetime, timedelta, timezone
from typing import Annotated, List, Optional
from app.services.intent_prompt_service import build_intent_prompt
from app.services.llm_service import prompt_llm
from app.services.intents import ALLOWED_INTENTS
from app.services.chatbot.state import ConversationState
from app.services.audit_service import log_audit
from app.services.get_user_by_id_service import get_user_by_id
from app.storage.storage_provider import StorageProvider
from app.storage.storage_factory import get_storage
from app.utils.status_codes import *
