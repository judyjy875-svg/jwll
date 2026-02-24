import os
import json
import base64
import uuid
from pathlib import Path
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import google.generativeai as genai
from PIL import Image
import io

from database import get_db
from models import UserGeneratedDesign, DesignRequest
from schemas import AIDesignRequest, AIDesignResponse, DesignRequestCreate, DesignRequestResponse
from routers.auth import get_current_active_user

router = APIRouter(prefix="/api/ai", tags=["AI Design"])

# Configure Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Create directories for generated images
GENERATED_DESIGNS_DIR = Path("static/generated_designs")
GENERATED_DESIGNS_DIR.mkdir(parents=True, exist_ok=True)

def construct_prompt(design_data: AIDesignRequest) -> str:
    """Construct a detailed prompt for AI image generation"""
    
    gemstone_text = ""
    if design_data.gemstone_type.lower() != "none":
        gemstone_text = f" adorned with a beautiful {design_data.gemstone_color} {design_data.gemstone_type} gemstone"
    
    prompt = f"""A professional, high-quality product photograph of an elegant {design_data.material} jewelry {design_data.type}.
    
The jewelry features a stunning {design_data.color} {design_data.karat} {design_data.material} finish with a {design_data.shape} design{gemstone_text}.

Style: Luxurious, elegant, photorealistic jewelry product photography
Lighting: Soft studio lighting highlighting the metallic shine and reflections
Background: Clean, minimal gradient or neutral backdrop that emphasizes the jewelry
Quality: 4K resolution, ultra-detailed, professional jewelry catalog style
Composition: Centered, three-quarter view showing the depth and craftsmanship

The piece should look like a high-end jewelry item suitable for a luxury e-commerce website.
"""
    return prompt

def generate_image_with_gemini(prompt: str) -> Optional[bytes]:
    """Generate image using Google Gemini API"""
    if not GEMINI_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Gemini API key not configured"
        )
    
    try:
        # Use the specified model
        model = genai.GenerativeModel('gemini-2.0-flash-exp-image-generation')
        
        # Generate content
        response = model.generate_content(prompt)
        
        # Handle response - check if we got image data
        if response.parts:
            for part in response.parts:
                if hasattr(part, 'inline_data') and part.inline_data:
                    # Extract image data from base64
                    image_data = part.inline_data.data
                    return image_data
        
        # If no image data found, try alternative approach
        # Sometimes the API might return text describing the generation
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="No image data received from Gemini API"
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating image: {str(e)}"
        )

@router.post("/generate-design", response_model=AIDesignResponse)
def generate_design(
    design_data: AIDesignRequest,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate a jewelry design using AI and save it"""
    
    # Construct the prompt
    prompt = construct_prompt(design_data)
    
    try:
        # Generate image
        image_bytes = generate_image_with_gemini(prompt)
        
        # Generate unique filename
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        filename = f"design_{current_user.id}_{timestamp}_{unique_id}.png"
        file_path = GENERATED_DESIGNS_DIR / filename
        
        # Save image to disk
        with open(file_path, 'wb') as f:
            f.write(image_bytes)
        
        # Save to database
        selected_options = {
            "type": design_data.type,
            "color": design_data.color,
            "shape": design_data.shape,
            "material": design_data.material,
            "karat": design_data.karat,
            "gemstone_type": design_data.gemstone_type,
            "gemstone_color": design_data.gemstone_color
        }
        
        design_record = UserGeneratedDesign(
            user_id=current_user.id,
            selected_options=selected_options,
            generated_image_url=f"static/generated_designs/{filename}"
        )
        
        db.add(design_record)
        db.commit()
        db.refresh(design_record)
        
        return AIDesignResponse(
            design_id=design_record.id,
            image_url=f"/static/generated_designs/{filename}",
            prompt_used=prompt,
            message="Design generated successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate design: {str(e)}"
        )

@router.get("/my-designs", response_model=list)
def get_my_designs(
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all designs generated by the current user"""
    designs = db.query(UserGeneratedDesign).filter(
        UserGeneratedDesign.user_id == current_user.id
    ).order_by(UserGeneratedDesign.created_at.desc()).all()
    
    return [
        {
            "id": d.id,
            "selected_options": d.selected_options,
            "generated_image_url": d.generated_image_url,
            "created_at": d.created_at
        }
        for d in designs
    ]

@router.get("/designs/{design_id}")
def get_design(
    design_id: int,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific design by ID"""
    design = db.query(UserGeneratedDesign).filter(
        UserGeneratedDesign.id == design_id,
        UserGeneratedDesign.user_id == current_user.id
    ).first()
    
    if not design:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Design not found"
        )
    
    return {
        "id": design.id,
        "selected_options": design.selected_options,
        "generated_image_url": design.generated_image_url,
        "created_at": design.created_at
    }

# ==================== Design Requests Endpoints ====================

@router.post("/design-requests", response_model=DesignRequestResponse)
def create_design_request(
    request_data: DesignRequestCreate,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new design request to jewelers"""
    
    # Verify design exists if provided
    if request_data.generated_design_id:
        design = db.query(UserGeneratedDesign).filter(
            UserGeneratedDesign.id == request_data.generated_design_id,
            UserGeneratedDesign.user_id == current_user.id
        ).first()
        
        if not design:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Design not found"
            )
    
    design_request = DesignRequest(
        user_id=current_user.id,
        jeweler_id=request_data.jeweler_id,
        generated_design_id=request_data.generated_design_id,
        description=request_data.description,
        attachment_url=request_data.attachment_url,
        estimated_budget=request_data.estimated_budget
    )
    
    db.add(design_request)
    db.commit()
    db.refresh(design_request)
    
    return design_request

@router.get("/design-requests", response_model=list)
def get_my_design_requests(
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all design requests made by the current user"""
    requests = db.query(DesignRequest).filter(
        DesignRequest.user_id == current_user.id
    ).order_by(DesignRequest.request_date.desc()).all()
    
    return [
        {
            "id": r.id,
            "jeweler_id": r.jeweler_id,
            "generated_design_id": r.generated_design_id,
            "request_date": r.request_date,
            "description": r.description,
            "estimated_budget": r.estimated_budget,
            "jeweler_price_offer": r.jeweler_price_offer,
            "status": r.status.value if r.status else None
        }
        for r in requests
    ]

@router.get("/design-requests/{request_id}")
def get_design_request(
    request_id: int,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific design request by ID"""
    request = db.query(DesignRequest).filter(
        DesignRequest.id == request_id,
        DesignRequest.user_id == current_user.id
    ).first()
    
    if not request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Design request not found"
        )
    
    return {
        "id": request.id,
        "jeweler_id": request.jeweler_id,
        "generated_design_id": request.generated_design_id,
        "request_date": request.request_date,
        "description": request.description,
        "attachment_url": request.attachment_url,
        "estimated_budget": request.estimated_budget,
        "jeweler_price_offer": request.jeweler_price_offer,
        "status": request.status.value if request.status else None
    }

# Fallback mock endpoint for testing without API key
@router.post("/generate-design-mock", response_model=AIDesignResponse)
def generate_design_mock(
    design_data: AIDesignRequest,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Mock endpoint for testing - generates a placeholder without calling Gemini API"""
    
    prompt = construct_prompt(design_data)
    
    # Create a simple placeholder image
    timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
    unique_id = str(uuid.uuid4())[:8]
    filename = f"design_mock_{current_user.id}_{timestamp}_{unique_id}.png"
    file_path = GENERATED_DESIGNS_DIR / filename
    
    # Create a simple colored placeholder image
    img = Image.new('RGB', (512, 512), color=(255, 215, 0))  # Gold color
    
    # Add some basic shapes to simulate jewelry
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    
    # Draw a simple ring/circle
    center_x, center_y = 256, 256
    radius = 150
    draw.ellipse(
        [center_x - radius, center_y - radius, center_x + radius, center_y + radius],
        outline=(218, 165, 32),
        width=20
    )
    
    # Save the placeholder
    img.save(file_path)
    
    # Save to database
    selected_options = {
        "type": design_data.type,
        "color": design_data.color,
        "shape": design_data.shape,
        "material": design_data.material,
        "karat": design_data.karat,
        "gemstone_type": design_data.gemstone_type,
        "gemstone_color": design_data.gemstone_color
    }
    
    design_record = UserGeneratedDesign(
        user_id=current_user.id,
        selected_options=selected_options,
        generated_image_url=f"static/generated_designs/{filename}"
    )
    
    db.add(design_record)
    db.commit()
    db.refresh(design_record)
    
    return AIDesignResponse(
        design_id=design_record.id,
        image_url=f"/static/generated_designs/{filename}",
        prompt_used=prompt,
        message="Mock design generated successfully (API key not configured or mock mode)"
    )
