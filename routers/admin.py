from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from datetime import datetime
import os
import shutil
from pathlib import Path

from database import get_db
from models import (
    User, Jeweler, Category, PaymentMethod, Product, ProductImage, 
    Order, DesignRequest, OrderStatus, DesignRequestStatus
)
from schemas import (
    JewelerCreate, JewelerUpdate, JewelerResponse,
    CategoryCreate, CategoryUpdate, CategoryResponse,
    PaymentMethodCreate, PaymentMethodUpdate, PaymentMethodResponse,
    ProductCreate, ProductUpdate, ProductResponse,
    OrderResponse, OrderUpdate, DesignRequestResponse, JewelerResponseRequest
)
from routers.auth import get_current_admin

router = APIRouter(prefix="/api/admin", tags=["Admin"])

# Create static directories if they don't exist
STATIC_DIR = Path("static")
UPLOADS_DIR = STATIC_DIR / "uploads"
QR_CODES_DIR = STATIC_DIR / "qr_codes"

UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
QR_CODES_DIR.mkdir(parents=True, exist_ok=True)

# ==================== Jeweler Management ====================
@router.post("/jewelers", response_model=JewelerResponse)
def create_jeweler(
    jeweler: JewelerCreate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    db_jeweler = Jeweler(**jeweler.dict())
    db.add(db_jeweler)
    db.commit()
    db.refresh(db_jeweler)
    return db_jeweler

@router.get("/jewelers", response_model=List[JewelerResponse])
def get_jewelers(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    jewelers = db.query(Jeweler).offset(skip).limit(limit).all()
    return jewelers

@router.get("/jewelers/{jeweler_id}", response_model=JewelerResponse)
def get_jeweler(
    jeweler_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    jeweler = db.query(Jeweler).filter(Jeweler.id == jeweler_id).first()
    if not jeweler:
        raise HTTPException(status_code=404, detail="Jeweler not found")
    return jeweler

@router.put("/jewelers/{jeweler_id}", response_model=JewelerResponse)
def update_jeweler(
    jeweler_id: int,
    jeweler_update: JewelerUpdate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    jeweler = db.query(Jeweler).filter(Jeweler.id == jeweler_id).first()
    if not jeweler:
        raise HTTPException(status_code=404, detail="Jeweler not found")
    
    update_data = jeweler_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(jeweler, field, value)
    
    db.commit()
    db.refresh(jeweler)
    return jeweler

@router.delete("/jewelers/{jeweler_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_jeweler(
    jeweler_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    jeweler = db.query(Jeweler).filter(Jeweler.id == jeweler_id).first()
    if not jeweler:
        raise HTTPException(status_code=404, detail="Jeweler not found")
    
    db.delete(jeweler)
    db.commit()
    return None

# ==================== Category Management ====================
@router.post("/categories", response_model=CategoryResponse)
def create_category(
    category: CategoryCreate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    db_category = Category(**category.dict())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

@router.get("/categories", response_model=List[CategoryResponse])
def get_categories(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    # Get only top-level categories with subcategories
    categories = db.query(Category).filter(Category.parent_id == None).offset(skip).limit(limit).all()
    return categories

@router.get("/categories/all", response_model=List[CategoryResponse])
def get_all_categories(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    categories = db.query(Category).offset(skip).limit(limit).all()
    return categories

@router.get("/categories/{category_id}", response_model=CategoryResponse)
def get_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category

@router.put("/categories/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    category_update: CategoryUpdate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    update_data = category_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(category, field, value)
    
    db.commit()
    db.refresh(category)
    return category

@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    db.delete(category)
    db.commit()
    return None

# ==================== Payment Method Management ====================
@router.post("/payment-methods", response_model=PaymentMethodResponse)
def create_payment_method(
    method: PaymentMethodCreate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    db_method = PaymentMethod(**method.dict())
    db.add(db_method)
    db.commit()
    db.refresh(db_method)
    return db_method

@router.post("/payment-methods/with-qr", response_model=PaymentMethodResponse)
def create_payment_method_with_qr(
    method_name: str = Form(...),
    is_active: bool = Form(True),
    notes: Optional[str] = Form(None),
    qr_code: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    qr_path = None
    if qr_code:
        file_ext = qr_code.filename.split('.')[-1]
        filename = f"qr_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.{file_ext}"
        file_path = QR_CODES_DIR / filename
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(qr_code.file, buffer)
        
        qr_path = f"static/qr_codes/{filename}"
    
    db_method = PaymentMethod(
        method_name=method_name,
        qr_code_image=qr_path,
        is_active=is_active,
        notes=notes
    )
    db.add(db_method)
    db.commit()
    db.refresh(db_method)
    return db_method

@router.get("/payment-methods", response_model=List[PaymentMethodResponse])
def get_payment_methods(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    methods = db.query(PaymentMethod).offset(skip).limit(limit).all()
    return methods

@router.get("/payment-methods/{method_id}", response_model=PaymentMethodResponse)
def get_payment_method(
    method_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    method = db.query(PaymentMethod).filter(PaymentMethod.id == method_id).first()
    if not method:
        raise HTTPException(status_code=404, detail="Payment method not found")
    return method

@router.put("/payment-methods/{method_id}", response_model=PaymentMethodResponse)
def update_payment_method(
    method_id: int,
    method_update: PaymentMethodUpdate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    method = db.query(PaymentMethod).filter(PaymentMethod.id == method_id).first()
    if not method:
        raise HTTPException(status_code=404, detail="Payment method not found")
    
    update_data = method_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(method, field, value)
    
    db.commit()
    db.refresh(method)
    return method

@router.delete("/payment-methods/{method_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_payment_method(
    method_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    method = db.query(PaymentMethod).filter(PaymentMethod.id == method_id).first()
    if not method:
        raise HTTPException(status_code=404, detail="Payment method not found")
    
    db.delete(method)
    db.commit()
    return None

# ==================== Product Management ====================
@router.post("/products", response_model=ProductResponse)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    # Get categories
    categories = db.query(Category).filter(Category.id.in_(product.category_ids)).all()
    
    db_product = Product(
        jeweler_id=product.jeweler_id,
        name=product.name,
        material=product.material,
        karat=product.karat,
        weight=product.weight,
        price=product.price,
        stock_quantity=product.stock_quantity,
        description=product.description,
        image_path=product.image_path,
        categories=categories
    )
    
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

@router.post("/products/{product_id}/images")
def add_product_image(
    product_id: int,
    image: UploadFile = File(...),
    display_order: int = Form(0),
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Save image
    file_ext = image.filename.split('.')[-1]
    filename = f"product_{product_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.{file_ext}"
    file_path = UPLOADS_DIR / filename
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)
    
    # Create image record
    product_image = ProductImage(
        product_id=product_id,
        image_path=f"static/uploads/{filename}",
        display_order=display_order
    )
    
    db.add(product_image)
    db.commit()
    db.refresh(product_image)
    
    return {"message": "Image added successfully", "image": product_image}

@router.get("/products", response_model=List[ProductResponse])
def get_admin_products(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    products = db.query(Product).options(
        joinedload(Product.images),
        joinedload(Product.categories),
        joinedload(Product.jeweler)
    ).offset(skip).limit(limit).all()
    return products

@router.put("/products/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_update: ProductUpdate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Update basic fields
    update_data = product_update.dict(exclude_unset=True, exclude={'category_ids'})
    for field, value in update_data.items():
        setattr(product, field, value)
    
    # Update categories if provided
    if product_update.category_ids is not None:
        categories = db.query(Category).filter(Category.id.in_(product_update.category_ids)).all()
        product.categories = categories
    
    db.commit()
    db.refresh(product)
    return product

@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db.delete(product)
    db.commit()
    return None

# ==================== Order Management ====================
@router.get("/orders", response_model=List[OrderResponse])
def get_all_orders(
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    query = db.query(Order).options(
        joinedload(Order.items).joinedload(OrderItem.product),
        joinedload(Order.payment_method),
        joinedload(Order.user)
    )
    
    if status:
        query = query.filter(Order.status == status)
    
    orders = query.order_by(Order.order_date.desc()).offset(skip).limit(limit).all()
    return orders

@router.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    order = db.query(Order).options(
        joinedload(Order.items).joinedload(OrderItem.product),
        joinedload(Order.payment_method),
        joinedload(Order.user)
    ).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@router.put("/orders/{order_id}/status", response_model=OrderResponse)
def update_order_status(
    order_id: int,
    order_update: OrderUpdate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order_update.status:
        order.status = OrderStatus(order_update.status)
    
    db.commit()
    db.refresh(order)
    return order

# ==================== Design Request Management ====================
@router.get("/design-requests", response_model=List[DesignRequestResponse])
def get_all_design_requests(
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    query = db.query(DesignRequest).options(
        joinedload(DesignRequest.user),
        joinedload(DesignRequest.jeweler),
        joinedload(DesignRequest.generated_design)
    )
    
    if status:
        query = query.filter(DesignRequest.status == status)
    
    requests = query.order_by(DesignRequest.request_date.desc()).offset(skip).limit(limit).all()
    return requests

@router.get("/design-requests/{request_id}", response_model=DesignRequestResponse)
def get_design_request(
    request_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    request = db.query(DesignRequest).options(
        joinedload(DesignRequest.user),
        joinedload(DesignRequest.jeweler),
        joinedload(DesignRequest.generated_design)
    ).filter(DesignRequest.id == request_id).first()
    
    if not request:
        raise HTTPException(status_code=404, detail="Design request not found")
    return request

@router.put("/design-requests/{request_id}/respond", response_model=DesignRequestResponse)
def respond_to_design_request(
    request_id: int,
    response_data: JewelerResponseRequest,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    request = db.query(DesignRequest).filter(DesignRequest.id == request_id).first()
    if not request:
        raise HTTPException(status_code=404, detail="Design request not found")
    
    request.jeweler_price_offer = response_data.jeweler_price_offer
    request.status = DesignRequestStatus(response_data.status)
    
    db.commit()
    db.refresh(request)
    return request
