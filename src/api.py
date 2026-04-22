"""FastAPI router for product extraction endpoints."""
from fastapi import APIRouter, UploadFile, File, Query, HTTPException
from src.models import ProductAttributes
from src.core import extract_product_attributes

router = APIRouter(prefix="/api", tags=["products"])

@router.post("/extract-attributes", response_model=ProductAttributes)
async def extract_attributes(
    file: UploadFile = File(...),
    domain: str = Query("Generic")
):
    """
    Extract product attributes from image.
    
    Args:
        file: Product image file
        domain: Product domain (Fashion, Electronics, Furniture, Food, Generic)
        
    Returns:
        ProductAttributes with extracted data
    """
    try:
        file_bytes = await file.read()
        result = extract_product_attributes(file_bytes, file.filename, domain)
        
        if not result:
            raise HTTPException(status_code=400, detail="Failed to extract attributes")
        
        return ProductAttributes(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
