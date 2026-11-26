# app/routes/routes_imports.py
from pydantic import BaseModel, Field
import requests
from fastapi import APIRouter, Depends, HTTPException, Response, File, UploadFile, Form, Path, Query, Request
import asyncio
#from starlette.responses import JSONResponse
from fastapi import APIRouter, Depends, HTTPException, Response, Request, status
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy.exc import NoResultFound
from sqlalchemy import or_, func
from app.utils.db import get_db
from app.schemas.user import UserCreate, UserResponse
from app.schemas.patient import PatientCreate, PatientResponse, PatientResponseWithOwner, PatientResponseWithReports, PatientUpdate
from app.schemas.report import ReportCreate, ReportResponse, ReportRename
from app.schemas.custom_report_format import CustomReportFormatCreate, CustomReportFormatResponse, CustomReportFormatUpdate
from app.schemas.input import InputCreate, InputResponse, ImportInput
from app.schemas.authentication import Token, UserSchema
from app.schemas.generation_status import GenerationStatusResponse, CreateGenerationStatus
from app.schemas.chatbot import ChatRequest, ChatResponse
from app.schemas.user_group import UserGroupCreate, UserGroupResponse
from app.schemas.admin import AdminResponse
from app.schemas.elevationrequest import ElevationRequestBody
from app.schemas.storage_browser import CredentialRequest
from app.services.patient_service import create_patient, get_patient_by_id
from app.services.report_service import create_report, get_report_by_id, transform_markdown_file
from app.services.custom_report_format_service import create_custom_report_format, get_custom_report_format_by_id
from app.services.authentication_service import get_token, login, ACCESS_TOKEN_EXPIRE_MINUTES, authenticate, validate_token, SECRET_KEY, ALGORITHM
from app.services.generation_status_service import get_generation_status_by_user_id, reset_generation_progress
from app.services.llm_service import cancel_generation
from app.services.chatbot.chatbot_service import answer_question
from app.services.admin_service import (
    get_current_user_from_token,
    require_role,
    request_elevation as request_elevation_service,
    reject_elevation as reject_elevation_service,
    approve_elevation as approve_elevation_service,
    revoke_elevation as revoke_elevation_service,
    check_elevation,
    search_users_for_admin,
    list_users_for_admin,
    create_user_for_admin,
    deactivate_user as deactivate_user_service,
    activate_user as activate_user_service,
    reset_user_password as reset_user_password_service,
    get_pending_requests as get_pending_requests_service,
    get_active_elevations as get_active_elevations_service,
    list_admin_elevations as list_admin_elevations_service,
    add_custom_report_format_to_organisation as add_custom_report_format_to_organisation_service,
    remove_custom_report_format_from_organisation as remove_custom_report_format_from_organisation_service,
    add_custom_report_format_to_user_group as add_custom_report_format_to_user_group_service,
    create_user_group_admin as create_user_group_admin_service,
    remove_custom_report_format_from_user_group as remove_custom_report_format_from_user_group_service,
    set_users_user_group_admin as set_users_user_group_admin_service,
    get_admin_by_id as get_admin_by_id_service,
    get_custom_report_formats as get_custom_report_formats_service
)
from uuid import UUID
from app.utils.status_codes import *
from typing import List
from app.services.user_service import (
    create_user,
    get_reports_by_user_id,
    get_patients_by_user_id,
    get_inputs_by_user_id,
    get_user_by_username,
    modify_patient, 
    search_patient, 
    delete_patient,
    search_report,
    get_custom_report_formats_by_user_id,
    search_notes,
    search_report_format,
    modify_custom_report_format,
    delete_custom_report_format
)
from app.services.audit_service import log_audit
from app.services.get_user_by_id_service import get_user_by_id
import mimetypes
import jwt
import datetime, socket
from app.services.conversation_store import get_conversation_state
from datetime import timedelta, datetime, timezone
import math
import logging
from typing_extensions import Annotated
from app.models.user_group import UserGroup
from app.storage.storage_provider import StorageProvider
from app.storage.storage_factory import get_storage
from app.services.storage_browser_service import list_storage_files

