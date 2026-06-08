from fastapi import APIRouter, Header, UploadFile, File, HTTPException
from typing import Optional
from felco_api.core.security import verify_token
from felco_api.services.import_service import import_csv_service


router = APIRouter()


@router.post("/activities/import-csv")
async def import_csv(
    file: UploadFile = File(...),
    authorization: Optional[str] = Header(None)
):
    try:
        decoded = verify_token(authorization)
        user_email = decoded.get("email")
        
        # Read file content asynchronously
        contents = await file.read()
        
        result = import_csv_service(file, user_email, contents)
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
