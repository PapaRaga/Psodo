# app/routes/generate_report.py

from app.routes.routes_imports import *
from app.models import Report, GenerationTask
from app.schemas.report_generation_request import ReportGenerationRequest
from app.services.generation_data_service import fetch_generate_data_from_db
from app.services.file_sanity_service import check_file_sanity
from app.services.generate_report_service import generate_custom_report
from app.services.audit_service import log_audit
from fastapi import BackgroundTasks
from datetime import datetime, timezone
from uuid import UUID
from app.utils.db import SessionLocal

router = APIRouter(prefix="/generate-report", tags=["report generation"])


# FIX 1: changed def -> async def, replaced asyncio.run() with await
async def run_generation(
    task_id: UUID,
    req: ReportGenerationRequest,
    app_state,
):
    """
    Background task wrapper that runs report generation.
    Updates GenerationTask on success/failure/cancellation.
    Creates its own database session.
    """
    print(
        f"[GENERATION] Starting task {task_id}"
    )
    
    db = SessionLocal()
    cancel = asyncio.Event()
    app_state.cancel_events[str(task_id)] = cancel

    try:
        storage: StorageProvider = get_storage()

        # Step 1: Fetch data
        custom_report_format, text_inputs, user, patient = fetch_generate_data_from_db(req, db)

        # Step 1b: Reset progress
        reset_generation_progress(db, req.user_id)

        # Step 2: Fetch again if needed
        custom_report_format, text_inputs, user, patient = fetch_generate_data_from_db(req, db)

        # Step 3: Run format-specific script (Markdown content)
        # FIX 1: await directly instead of asyncio.run()
        print(
            f"[GENERATION] Starting report generation for {task_id}"
        )
        
        markdown_file = await generate_custom_report(
            custom_report_format, text_inputs, req.user_id, db, cancel=cancel
        )

        print(
            f"[GENERATION] Report generation finished for {task_id}"
        )

        original_filename = f"{custom_report_format.title.replace(' ', '_')}.md"
        timestamp = datetime.now(timezone.utc)
        unique_name = f"{timestamp}_{original_filename}"

        # Step 3b: Sanity check with error logging
        try:
            check_file_sanity(markdown_file, unique_name)
        except HTTPException as e:
            print("Sanity check failed:", e.detail)
            raise e

        # Step 4: Upload to MinIO
        markdown_key = storage.upload_file(
            org_id=user.organisation_id,
            user_id=user.user_id,
            file_type="markdown",
            filename=unique_name,
            file_buffer=markdown_file,
            category="reports",
        )

        # Step 5: Create report record
        new_report = Report(
            custom_reportformat_id=custom_report_format.custom_format_id,
            user_id=user.user_id,
            patient_id=patient.patient_id,
            markdown_filepath=markdown_key,
            inputs=text_inputs,
            filename=unique_name
        )
        db.add(new_report)
        db.commit()
        db.refresh(new_report)

        log_audit(
            db,
            log_type="user",
            action="GENERATED_REPORT",
            endpoint="/generate-report/",
            actor_user_id=user.user_id,
            actor_name=f"{user.fname} {user.lname}",
            item_id=new_report.report_id,
            item_name=new_report.filename,
        )

        # Update task as complete
        task = db.query(GenerationTask).filter(GenerationTask.id == task_id).first()
        if task:
            task.generation_task_complete = True
            task.report_id = new_report.report_id
            db.commit()

    except asyncio.CancelledError:
        print(
            f"[GENERATION] Task {task_id} cancelled"
        )
        task = db.query(GenerationTask).filter(GenerationTask.id == task_id).first()
        if task:
            task.error = "cancelled"
            db.commit()
    except Exception as e:
        print(f"Error in run_generation for task {task_id}: {str(e)}")
        task = db.query(GenerationTask).filter(GenerationTask.id == task_id).first()
        if task:
            task.error = str(e)
            db.commit()
    finally:
        print(
            f"[GENERATION] Cleaning up task {task_id}"
        )
        if str(task_id) in app_state.cancel_events:
            del app_state.cancel_events[str(task_id)]
        db.close()


@router.post("/")
async def generate_report(
    response: Response,
    request: Request,
    req: ReportGenerationRequest,
    background_tasks: BackgroundTasks,  # moved up here
    db: Session = Depends(get_db),
    token = Depends(get_token),
):
    validate_token(response, token)

    # Create GenerationTask row
    task = GenerationTask(
        user_id=req.user_id,
        generation_task_complete=False
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    # Kick off background task
    background_tasks.add_task(
        run_generation,
        task.id,
        req,
        request.app.state
    )

    response.status_code = 202
    return {"task_id": str(task.id)}


@router.post("/cancel/{task_id}")
def cancel_report_generation(
    task_id: UUID,
    response: Response,
    request: Request,
    db: Session = Depends(get_db),
    token = Depends(get_token)
):
    validate_token(response, token)

    task = db.query(GenerationTask).filter(
        GenerationTask.id == task_id,
        GenerationTask.user_id == get_current_user_from_token(response, token, db).user_id
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found or permission denied")

    if task.generation_task_complete or task.error:
        raise HTTPException(status_code=409, detail="Task already completed or failed")

    cancel_event = request.app.state.cancel_events.get(str(task_id))
    if cancel_event:
        print(
            f"[CANCEL] Setting cancellation event for task {task_id}"
        )
        cancel_event.set()
        print(
            f"[CANCEL] Cancellation event set for task {task_id}"
        )
        return JSONResponse({"status": "cancellation_requested"}, status_code=200)

    raise HTTPException(status_code=409, detail="Nothing to cancel")
