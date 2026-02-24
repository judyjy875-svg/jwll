from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from enum import Enum

# Enums for Pydantic
class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class DesignRequestStatus(str, Enum):
    PENDING = "pending"
    REVIEWED = "reviewed"
    QUOTED = "quoted"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    COMPLETED = "completed"

# ==================== User Schemas ====================
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    first_name: Optional[str] = Field(None, max_length=50)
    last_name: Optional[str] = Field(None, max_length=50)
    phone: Optional[str] = Field(None, max_length=20)
    gender: Optional[str] = Field(None, max_length=10)
    address: Optional[str] = None

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)
    dob: Optional[datetime] = None

class UserUpdate(BaseModel):
    first_name: Optional[str] = Field(None, max_length=50)
    last_name: Optional[str] = Field(None, max_length=50)
    phone: Optional[str] = Field(None, max_length=20)
    gender: Optional[str] = Field(None, max_length=10)
    address: Optional[str] = None

class UserResponse(UserBase):
    id: int
    dob: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== Jeweler Schemas ====================
class JewelerBase(BaseModel):
    name: str = Field(..., max_length=100)
    shop_name: Optional[str] = Field(None, max_length=100)
    bio: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = Field(None, max_length=20)
    email: Optional[EmailStr] = None
    rating: Optional[float] = Field(default=0.0, ge=0.0, le=5.0)

class JewelerCreate(JewelerBase):
    pass

class JewelerUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    shop_name: Optional[str] = Field(None, max_length=100)
    bio: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = Field(None, max_length=20)
    email: Optional[EmailStr] = None
    rating: Optional[float] = Field(None, ge=0.0, le=5.0)

class JewelerResponse(JewelerBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== Category Schemas ====================
class CategoryBase(BaseModel):
    name: str = Field(..., max_length=100)
    parent_id: Optional[int] = None

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    parent_id: Optional[int] = None

class CategoryResponse(CategoryBase):
    id: int
    subcategories: List['CategoryResponse'] = []
    
    class Config:
        from_attributes = True

# ==================== Payment Method Schemas ====================
class PaymentMethodBase(BaseModel):
    method_name: str = Field(..., max_length=50)
    qr_code_image: Optional[str] = Field(None, max_length=255)
    is_active: bool = True
    notes: Optional[str] = None

class PaymentMethodCreate(PaymentMethodBase):
    pass

class PaymentMethodUpdate(BaseModel):
    method_name: Optional[str] = Field(None, max_length=50)
    qr_code_image: Optional[str] = Field(None, max_length=255)
    is_active: Optional[bool] = None
    notes: Optional[str] = None

class PaymentMethodResponse(PaymentMethodBase):
    id: int
    
    class Config:
        from_attributes = True

# ==================== Product Image Schemas ====================
class ProductImageBase(BaseModel):
    image_path: str = Field(..., max_length=255)
    display_order: int = 0

class ProductImageCreate(ProductImageBase):
    product_id: int

class ProductImageResponse(ProductImageBase):
    id: int
    product_id: int
    
    class Config:
        from_attributes = True

# ==================== Product Schemas ====================
class ProductBase(BaseModel):
    name: str = Field(..., max_length=200)
    material: Optional[str] = Field(None, max_length=50)
    karat: Optional[str] = Field(None, max_length=10)
    weight: Optional[float] = None
    price: float = Field(..., ge=0)
    stock_quantity: int = Field(default=0, ge=0)
    description: Optional[str] = None
    image_path: Optional[str] = Field(None, max_length=255)

class ProductCreate(ProductBase):
    jeweler_id: int
    category_ids: List[int] = []

class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=200)
    material: Optional[str] = Field(None, max_length=50)
    karat: Optional[str] = Field(None, max_length=10)
    weight: Optional[float] = None
    price: Optional[float] = Field(None, ge=0)
    stock_quantity: Optional[int] = Field(None, ge=0)
    description: Optional[str] = None
    image_path: Optional[str] = Field(None, max_length=255)
    jeweler_id: Optional[int] = None
    category_ids: Optional[List[int]] = None

class ProductResponse(ProductBase):
    id: int
    jeweler_id: int
    images: List[ProductImageResponse] = []
    categories: List[CategoryResponse] = []
    jeweler: Optional[JewelerResponse] = None
    
    class Config:
        from_attributes = True

# ==================== Cart Schemas ====================
class CartItemBase(BaseModel):
    product_id: int
    quantity: int = Field(..., ge=1)

class CartItemCreate(CartItemBase):
    pass

class CartItemUpdate(BaseModel):
    quantity: int = Field(..., ge=1)

class CartItemResponse(CartItemBase):
    id: int
    cart_id: int
    product: Optional[ProductResponse] = None
    
    class Config:
        from_attributes = True

class CartResponse(BaseModel):
    id: int
    user_id: int
    updated_at: datetime
    items: List[CartItemResponse] = []
    total_amount: float = 0.0
    
    class Config:
        from_attributes = True

# ==================== Order Schemas ====================
class OrderItemBase(BaseModel):
    product_id: int
    quantity: int = Field(..., ge=1)

class OrderItemCreate(OrderItemBase):
    pass

class OrderItemResponse(OrderItemBase):
    id: int
    order_id: int
    unit_price: float
    subtotal: float
    product: Optional[ProductResponse] = None
    
    class Config:
        from_attributes = True

class OrderCreate(BaseModel):
    payment_method_id: Optional[int] = None
    shipping_address: Optional[str] = None
    transfer_receipt: Optional[str] = None

class OrderUpdate(BaseModel):
    status: Optional[OrderStatus] = None
    payment_method_id: Optional[int] = None
    shipping_address: Optional[str] = None
    transfer_receipt: Optional[str] = None

class OrderResponse(BaseModel):
    id: int
    user_id: int
    payment_method_id: Optional[int]
    order_date: datetime
    status: OrderStatus
    total_amount: float
    shipping_address: Optional[str]
    transfer_receipt: Optional[str]
    items: List[OrderItemResponse] = []
    payment_method: Optional[PaymentMethodResponse] = None
    
    class Config:
        from_attributes = True

# ==================== User Generated Design Schemas ====================
class UserGeneratedDesignBase(BaseModel):
    selected_options: dict

class UserGeneratedDesignCreate(UserGeneratedDesignBase):
    pass

class UserGeneratedDesignResponse(UserGeneratedDesignBase):
    id: int
    user_id: int
    generated_image_url: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== Design Request Schemas ====================
class DesignRequestBase(BaseModel):
    jeweler_id: Optional[int] = None
    generated_design_id: Optional[int] = None
    description: Optional[str] = None
    attachment_url: Optional[str] = None
    estimated_budget: Optional[float] = None

class DesignRequestCreate(DesignRequestBase):
    pass

class DesignRequestUpdate(BaseModel):
    description: Optional[str] = None
    attachment_url: Optional[str] = None
    estimated_budget: Optional[float] = None

class JewelerResponseRequest(BaseModel):
    jeweler_price_offer: float = Field(..., ge=0)
    status: DesignRequestStatus = DesignRequestStatus.QUOTED

class DesignRequestResponse(DesignRequestBase):
    id: int
    user_id: int
    request_date: datetime
    jeweler_price_offer: Optional[float]
    status: DesignRequestStatus
    user: Optional[UserResponse] = None
    jeweler: Optional[JewelerResponse] = None
    generated_design: Optional[UserGeneratedDesignResponse] = None
    
    class Config:
        from_attributes = True

# ==================== AI Design Schemas ====================
class AIDesignRequest(BaseModel):
    type: str = Field(..., description="Type of jewelry: Ring, Necklace, Bracelet, Earring, etc.")
    color: str = Field(..., description="Metal color: Yellow, White, Rose, etc.")
    shape: str = Field(..., description="Shape: Round, Oval, Square, Heart, etc.")
    material: str = Field(..., description="Material: Silver, Gold, Platinum, etc.")
    karat: str = Field(..., description="Karat: 18k, 21k, 24k, etc.")
    gemstone_type: str = Field(..., description="Gemstone: Diamond, Ruby, Sapphire, Emerald, None, etc.")
    gemstone_color: str = Field(..., description="Gemstone color: Clear, Red, Blue, Green, etc.")

class AIDesignResponse(BaseModel):
    design_id: int
    image_url: str
    prompt_used: str
    message: str

# ==================== Auth Schemas ====================
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    username: Optional[str] = None

class LoginRequest(BaseModel):
    username: str
    password: str

class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)
    first_name: Optional[str] = Field(None, max_length=50)
    last_name: Optional[str] = Field(None, max_length=50)
    phone: Optional[str] = Field(None, max_length=20)
