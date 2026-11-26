# app/services/generation_status_service.py

from app.services.services_imports import *

def get_generation_status_by_user_id(db: Session, user_id: UUID) -> GenerationStatus:
    status = db.query(GenerationStatus).filter(GenerationStatus.owner_id == user_id).first()
    if not status:
        raise HTTPException(status_code=NOT_FOUND, detail="Generation status not found.")
    return status

def create_generation_status(db: Session, gen_status_data: CreateGenerationStatus) -> GenerationStatus: # only to be called by create_user
    new_gen_status = GenerationStatus(
        owner_id = gen_status_data.owner_id
    )

    db.add(new_gen_status)
    db.commit()
    db.refresh(new_gen_status)
    return new_gen_status

def update_generation_progress(
    db: Session,
    user_id: UUID,
    numerator: Optional[int] = None,
    denominator: Optional[int] = None
) -> GenerationStatus:
    status = db.query(GenerationStatus).filter(GenerationStatus.owner_id == user_id).first()
    
    if not status:
        # Verify the user exists before creating a generation status
        user = get_user_by_id(db, user_id, endpoint="/generate-report/", action="VERIFY_USER_EXISTS_FOR_GEN_STATUS", detail="SYSTEM")
        if not user:
            raise HTTPException(status_code=NOT_FOUND, detail="User not found.")
        
        # User exists but has no generation status — create one
        gen_status_data = CreateGenerationStatus(owner_id=user_id)
        status = create_generation_status(db, gen_status_data)

    # Apply updates if provided
    if numerator is not None:
        status.progress_numerator = numerator
    if denominator is not None:
        status.progress_denominator = denominator

    # Ensure numerator does not exceed denominator
    if status.progress_numerator > status.progress_denominator:
        status.progress_numerator = 100
        status.progress_denominator = 100

    db.commit()
    db.refresh(status)
    return status


# Reset progress to default (0/100)
def reset_generation_progress(db: Session, user_id: UUID) -> GenerationStatus:
    return update_generation_progress(db, user_id, numerator=0, denominator=100)