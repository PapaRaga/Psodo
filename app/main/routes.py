# app/main/routes.py

import os
from fastapi import FastAPI

ENVIRONMENT = os.getenv("ENVIRONMENT", "production").lower()
IS_LOCAL_DEV = ENVIRONMENT in ("local", "development", "dev", "test")

from app.routes import (
    generate_report,
    patient_routes,
    user_routes,
    report_routes,
    input_routes,
    authentication_routes,
    generation_status_routes,
    generation_task_routes,
    tinymce,
    admin_routes,
    custom_report_format_routes,
    chatbot_routes,
    mobile_app_routes,
    health,
    setup_routes,
    development_user_creation_routes,
    storage_browser
)


def register_routes(app: FastAPI):
    app.include_router(generate_report.router, prefix="/api")
    app.include_router(user_routes.router, prefix="/api")
    app.include_router(patient_routes.router, prefix="/api")
    app.include_router(report_routes.router, prefix="/api")
    app.include_router(input_routes.router, prefix="/api")
    app.include_router(authentication_routes.router, prefix="/api")
    app.include_router(generation_status_routes.router, prefix="/api")
    app.include_router(generation_task_routes.router, prefix="/api")
    app.include_router(tinymce.router, prefix="/api")
    app.include_router(admin_routes.router, prefix="/api")
    app.include_router(custom_report_format_routes.router, prefix="/api")
    app.include_router(chatbot_routes.router, prefix="/api")
    app.include_router(mobile_app_routes.router, prefix="/api")
    app.include_router(health.router)
    app.include_router(setup_routes.router, prefix="/api")
    app.include_router(storage_browser.router, prefix="/api")

    if IS_LOCAL_DEV:
        app.include_router(development_user_creation_routes.router, prefix="/api")