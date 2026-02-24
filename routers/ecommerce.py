from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from datetime import datetime

from database import get_db
from models import Product, Cart, CartItem, Order, OrderItem, ProductImage, Category, PaymentMethod, OrderStatus
from schemas import (
    ProductResponse, CartResponse, CartItemCreate, CartItemUpdate,
    OrderCreate, OrderResponse, OrderUpdate, PaymentMethodResponse
)
from routers.auth import get_current_active_user

router = APIRouter(prefix="/api/ecommerce", tags=["E-Commerce"])

# ==================== Products Endpoints ====================
@router.get("/products", response_model=List[ProductResponse])
def get_products(
    category_id: Optional[int] = Query(None),
    material: Optional[str] = Query(None),
    karat: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    search: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    query = db.query(Product).options(
        joinedload(Product.images),
        joinedload(Product.categories),
        joinedload(Product.jeweler)
    )
    
    # Apply filters
    if category_id:
        query = query.join(Product.categories).filter(Category.id == category_id)
    if material:
        query = query.filter(Product.material.ilike(f"%{material}%"))
    if karat:
        query = query.filter(Product.karat == karat)
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)
    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))
    
    products = query.offset(skip).limit(limit).all()
    return products

@router.get("/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).options(
        joinedload(Product.images),
        joinedload(Product.categories),
        joinedload(Product.jeweler)
    ).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    return product

# ==================== Cart Endpoints ====================
@router.get("/cart", response_model=CartResponse)
def get_cart(
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    cart = db.query(Cart).options(
        joinedload(Cart.items).joinedload(CartItem.product).joinedload(Product.images)
    ).filter(Cart.user_id == current_user.id).first()
    
    if not cart:
        cart = Cart(user_id=current_user.id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    
    # Calculate total
    total = sum(
        item.product.price * item.quantity 
        for item in cart.items 
        if item.product
    )
    
    return {
        **cart.__dict__,
        'total_amount': total
    }

@router.post("/cart/items", response_model=CartResponse)
def add_to_cart(
    item: CartItemCreate,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # Get or create cart
    cart = db.query(Cart).filter(Cart.user_id == current_user.id).first()
    if not cart:
        cart = Cart(user_id=current_user.id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    
    # Check product exists and has stock
    product = db.query(Product).filter(Product.id == item.product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    if product.stock_quantity < item.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Not enough stock. Available: {product.stock_quantity}"
        )
    
    # Check if item already in cart
    cart_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.product_id == item.product_id
    ).first()
    
    if cart_item:
        cart_item.quantity += item.quantity
    else:
        cart_item = CartItem(
            cart_id=cart.id,
            product_id=item.product_id,
            quantity=item.quantity
        )
        db.add(cart_item)
    
    cart.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(cart)
    
    return get_cart(current_user, db)

@router.put("/cart/items/{item_id}", response_model=CartResponse)
def update_cart_item(
    item_id: int,
    item_update: CartItemUpdate,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    cart_item = db.query(CartItem).join(Cart).filter(
        CartItem.id == item_id,
        Cart.user_id == current_user.id
    ).first()
    
    if not cart_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found"
        )
    
    # Check stock
    if cart_item.product.stock_quantity < item_update.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Not enough stock. Available: {cart_item.product.stock_quantity}"
        )
    
    cart_item.quantity = item_update.quantity
    cart_item.cart.updated_at = datetime.utcnow()
    db.commit()
    
    return get_cart(current_user, db)

@router.delete("/cart/items/{item_id}", response_model=CartResponse)
def remove_cart_item(
    item_id: int,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    cart_item = db.query(CartItem).join(Cart).filter(
        CartItem.id == item_id,
        Cart.user_id == current_user.id
    ).first()
    
    if not cart_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found"
        )
    
    db.delete(cart_item)
    cart_item.cart.updated_at = datetime.utcnow()
    db.commit()
    
    return get_cart(current_user, db)

@router.delete("/cart", response_model=CartResponse)
def clear_cart(
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    cart = db.query(Cart).filter(Cart.user_id == current_user.id).first()
    if cart:
        for item in cart.items:
            db.delete(item)
        cart.updated_at = datetime.utcnow()
        db.commit()
    
    return get_cart(current_user, db)

# ==================== Checkout Endpoints ====================
@router.post("/checkout", response_model=OrderResponse)
def checkout(
    order_data: OrderCreate,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # Get cart
    cart = db.query(Cart).options(
        joinedload(Cart.items).joinedload(CartItem.product)
    ).filter(Cart.user_id == current_user.id).first()
    
    if not cart or not cart.items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cart is empty"
        )
    
    # Calculate total
    total_amount = 0
    order_items_data = []
    
    for cart_item in cart.items:
        product = cart_item.product
        if not product:
            continue
        
        if product.stock_quantity < cart_item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Not enough stock for {product.name}. Available: {product.stock_quantity}"
            )
        
        subtotal = product.price * cart_item.quantity
        total_amount += subtotal
        
        order_items_data.append({
            'product_id': product.id,
            'quantity': cart_item.quantity,
            'unit_price': product.price,
            'subtotal': subtotal
        })
    
    # Create order
    order = Order(
        user_id=current_user.id,
        payment_method_id=order_data.payment_method_id,
        total_amount=total_amount,
        shipping_address=order_data.shipping_address,
        transfer_receipt=order_data.transfer_receipt,
        status=OrderStatus.PENDING
    )
    
    db.add(order)
    db.commit()
    db.refresh(order)
    
    # Create order items and update stock
    for item_data in order_items_data:
        order_item = OrderItem(
            order_id=order.id,
            **item_data
        )
        db.add(order_item)
        
        # Update stock
        product = db.query(Product).filter(Product.id == item_data['product_id']).first()
        product.stock_quantity -= item_data['quantity']
    
    # Clear cart
    for item in cart.items:
        db.delete(item)
    
    db.commit()
    db.refresh(order)
    
    # Load full order with relationships
    return db.query(Order).options(
        joinedload(Order.items).joinedload(OrderItem.product),
        joinedload(Order.payment_method)
    ).filter(Order.id == order.id).first()

@router.get("/orders", response_model=List[OrderResponse])
def get_my_orders(
    status: Optional[str] = Query(None),
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(Order).options(
        joinedload(Order.items).joinedload(OrderItem.product),
        joinedload(Order.payment_method)
    ).filter(Order.user_id == current_user.id)
    
    if status:
        query = query.filter(Order.status == status)
    
    orders = query.order_by(Order.order_date.desc()).all()
    return orders

@router.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).options(
        joinedload(Order.items).joinedload(OrderItem.product),
        joinedload(Order.payment_method)
    ).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    return order

@router.get("/payment-methods", response_model=List[PaymentMethodResponse])
def get_payment_methods(db: Session = Depends(get_db)):
    methods = db.query(PaymentMethod).filter(PaymentMethod.is_active == True).all()
    return methods
