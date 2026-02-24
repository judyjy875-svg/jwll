"""
Database Seeder for Jewelry E-commerce Application
This script clears existing data and populates the database with sample data.
"""

from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, User, Jeweler, Category, PaymentMethod, Product, ProductImage, Cart
from passlib.context import CryptContext
from datetime import datetime

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password):
    return pwd_context.hash(password)

def clear_database(db: Session):
    """Clear all existing data from the database"""
    print("Clearing existing data...")
    
    # Delete in reverse order of dependencies
    db.query(ProductImage).delete()
    db.query(Product).delete()
    db.query(Cart).delete()
    db.query(Category).delete()
    db.query(PaymentMethod).delete()
    db.query(Jeweler).delete()
    db.query(User).delete()
    
    db.commit()
    print("Database cleared.")

def seed_users(db: Session):
    """Seed users data"""
    print("Seeding users...")
    
    users = [
        User(
            username="admin",
            email="admin@jewelry.com",
            password=get_password_hash("admin123"),
            first_name="Admin",
            last_name="User",
            phone="+966501234567",
            is_admin=True,
            created_at=datetime.utcnow()
        ),
        User(
            username="user1",
            email="user1@example.com",
            password=get_password_hash("user123"),
            first_name="Ahmed",
            last_name="Al-Farsi",
            phone="+966502345678",
            address="Riyadh, Saudi Arabia",
            is_admin=False,
            created_at=datetime.utcnow()
        ),
        User(
            username="user2",
            email="user2@example.com",
            password=get_password_hash("user123"),
            first_name="Fatima",
            last_name="Al-Rashid",
            phone="+966503456789",
            address="Jeddah, Saudi Arabia",
            is_admin=False,
            created_at=datetime.utcnow()
        ),
        User(
            username="user3",
            email="user3@example.com",
            password=get_password_hash("user123"),
            first_name="Mohammed",
            last_name="Al-Saud",
            phone="+966504567890",
            address="Dammam, Saudi Arabia",
            is_admin=False,
            created_at=datetime.utcnow()
        ),
        User(
            username="user4",
            email="user4@example.com",
            password=get_password_hash("user123"),
            first_name="Aisha",
            last_name="Al-Ghamdi",
            phone="+966505678901",
            address="Makkah, Saudi Arabia",
            is_admin=False,
            created_at=datetime.utcnow()
        ),
    ]
    
    db.add_all(users)
    db.commit()
    
    # Create carts for users
    for user in users:
        cart = Cart(user_id=user.id)
        db.add(cart)
    
    db.commit()
    print(f"Created {len(users)} users")
    return users

def seed_jewelers(db: Session):
    """Seed jewelers data"""
    print("Seeding jewelers...")
    
    jewelers = [
        Jeweler(
            name="Ahmad Al-Johari",
            shop_name="Al-Johari Jewelry",
            bio="Master jeweler with 20+ years of experience in crafting exquisite gold and diamond pieces.",
            address="Al-Olaya District, Riyadh, Saudi Arabia",
            phone="+966511111111",
            email="info@aljohari.com",
            rating=4.9,
            created_at=datetime.utcnow()
        ),
        Jeweler(
            name="Sarah Goldsmith",
            shop_name="Golden Elegance",
            bio="Specializing in modern and traditional designs with a focus on unique custom pieces.",
            address="Tahlia Street, Jeddah, Saudi Arabia",
            phone="+966522222222",
            email="contact@goldenelegance.sa",
            rating=4.7,
            created_at=datetime.utcnow()
        ),
        Jeweler(
            name="Khalid Diamond",
            shop_name="Royal Diamonds",
            bio="Premium diamond specialist offering certified stones and bespoke jewelry design services.",
            address="King Fahd Road, Dammam, Saudi Arabia",
            phone="+966533333333",
            email="sales@royaldiamonds.sa",
            rating=4.8,
            created_at=datetime.utcnow()
        ),
    ]
    
    db.add_all(jewelers)
    db.commit()
    print(f"Created {len(jewelers)} jewelers")
    return jewelers

def seed_payment_methods(db: Session):
    """Seed payment methods"""
    print("Seeding payment methods...")
    
    methods = [
        PaymentMethod(
            method_name="Bank Transfer - Al-Rajhi Bank",
            qr_code_image="static/qr_codes/rajhi_bank.png",
            is_active=True,
            notes="Account: SA0380000000608010167519 | Name: Jewelry E-commerce Co."
        ),
        PaymentMethod(
            method_name="Bank Transfer - National Commercial Bank (NCB)",
            qr_code_image="static/qr_codes/ncb_bank.png",
            is_active=True,
            notes="Account: SA6610000016116260000104 | Name: Jewelry E-commerce Co."
        ),
    ]
    
    db.add_all(methods)
    db.commit()
    print(f"Created {len(methods)} payment methods")
    return methods

def seed_categories(db: Session):
    """Seed categories with subcategories"""
    print("Seeding categories...")
    
    # Main categories
    main_categories = [
        Category(name="Rings"),
        Category(name="Necklaces"),
        Category(name="Bracelets"),
        Category(name="Earrings"),
    ]
    
    db.add_all(main_categories)
    db.commit()
    
    # Subcategories
    subcategories = [
        # Rings subcategories
        Category(name="Engagement Rings", parent_id=main_categories[0].id),
        Category(name="Wedding Bands", parent_id=main_categories[0].id),
        Category(name="Fashion Rings", parent_id=main_categories[0].id),
        
        # Necklaces subcategories
        Category(name="Gold Chains", parent_id=main_categories[1].id),
        Category(name="Pendants", parent_id=main_categories[1].id),
        Category(name="Statement Necklaces", parent_id=main_categories[1].id),
        
        # Bracelets subcategories
        Category(name="Bangles", parent_id=main_categories[2].id),
        Category(name="Charm Bracelets", parent_id=main_categories[2].id),
        Category(name="Tennis Bracelets", parent_id=main_categories[2].id),
        
        # Earrings subcategories
        Category(name="Studs", parent_id=main_categories[3].id),
        Category(name="Hoop Earrings", parent_id=main_categories[3].id),
        Category(name="Drop Earrings", parent_id=main_categories[3].id),
    ]
    
    db.add_all(subcategories)
    db.commit()
    
    all_categories = main_categories + subcategories
    print(f"Created {len(all_categories)} categories")
    return all_categories

def seed_products(db: Session, jewelers, categories):
    """Seed products with images"""
    print("Seeding products...")
    
    products_data = [
        {
            "name": "18K Gold Diamond Solitaire Ring",
            "material": "Gold",
            "karat": "18K",
            "weight": 3.5,
            "price": 4500.00,
            "stock_quantity": 10,
            "description": "Elegant 18K gold ring featuring a brilliant 0.5 carat diamond solitaire. Perfect for engagements or special occasions.",
            "image_path": "static/uploads/ring_1.jpg",
            "jeweler_idx": 0,
            "category_idxs": [0, 4]  # Rings, Engagement Rings
        },
        {
            "name": "21K Gold Wedding Band",
            "material": "Gold",
            "karat": "21K",
            "weight": 5.2,
            "price": 3200.00,
            "stock_quantity": 15,
            "description": "Classic 21K gold wedding band with a polished finish. Timeless design for your special day.",
            "image_path": "static/uploads/ring_2.jpg",
            "jeweler_idx": 0,
            "category_idxs": [0, 5]  # Rings, Wedding Bands
        },
        {
            "name": "Ruby and Diamond Statement Necklace",
            "material": "Gold",
            "karat": "18K",
            "weight": 25.0,
            "price": 12500.00,
            "stock_quantity": 3,
            "description": "Stunning statement necklace featuring natural rubies surrounded by brilliant diamonds. A true masterpiece.",
            "image_path": "static/uploads/necklace_1.jpg",
            "jeweler_idx": 1,
            "category_idxs": [1, 8]  # Necklaces, Statement Necklaces
        },
        {
            "name": "White Gold Tennis Bracelet",
            "material": "White Gold",
            "karat": "18K",
            "weight": 12.0,
            "price": 8500.00,
            "stock_quantity": 5,
            "description": "Elegant tennis bracelet featuring 3 carats of VS clarity diamonds set in 18K white gold.",
            "image_path": "static/uploads/bracelet_1.jpg",
            "jeweler_idx": 2,
            "category_idxs": [2, 11]  # Bracelets, Tennis Bracelets
        },
        {
            "name": "Sapphire Stud Earrings",
            "material": "White Gold",
            "karat": "18K",
            "weight": 2.8,
            "price": 2800.00,
            "stock_quantity": 8,
            "description": "Beautiful blue sapphire stud earrings with diamond halo setting. Perfect for everyday elegance.",
            "image_path": "static/uploads/earrings_1.jpg",
            "jeweler_idx": 2,
            "category_idxs": [3, 12]  # Earrings, Studs
        },
        {
            "name": "Traditional Gold Bangle Set",
            "material": "Gold",
            "karat": "21K",
            "weight": 35.0,
            "price": 9800.00,
            "stock_quantity": 6,
            "description": "Set of 4 traditional 21K gold bangles with intricate filigree work. Perfect for weddings and celebrations.",
            "image_path": "static/uploads/bangle_1.jpg",
            "jeweler_idx": 0,
            "category_idxs": [2, 9]  # Bracelets, Bangles
        },
        {
            "name": "Emerald Pendant Necklace",
            "material": "Gold",
            "karat": "18K",
            "weight": 8.5,
            "price": 5600.00,
            "stock_quantity": 4,
            "description": "Elegant emerald pendant with diamond accents on an 18K gold chain. A piece that demands attention.",
            "image_path": "static/uploads/pendant_1.jpg",
            "jeweler_idx": 1,
            "category_idxs": [1, 7]  # Necklaces, Pendants
        },
        {
            "name": "Rose Gold Hoop Earrings",
            "material": "Rose Gold",
            "karat": "18K",
            "weight": 4.2,
            "price": 1800.00,
            "stock_quantity": 20,
            "description": "Trendy rose gold hoop earrings with a modern twist. Lightweight and perfect for daily wear.",
            "image_path": "static/uploads/hoops_1.jpg",
            "jeweler_idx": 1,
            "category_idxs": [3, 13]  # Earrings, Hoop Earrings
        },
        {
            "name": "Platinum Diamond Eternity Ring",
            "material": "Platinum",
            "karat": "PT950",
            "weight": 4.0,
            "price": 7200.00,
            "stock_quantity": 7,
            "description": "Exquisite platinum eternity ring featuring 1 carat of round brilliant diamonds. Symbol of eternal love.",
            "image_path": "static/uploads/eternity_1.jpg",
            "jeweler_idx": 2,
            "category_idxs": [0, 5]  # Rings, Wedding Bands
        },
        {
            "name": "Pearl and Diamond Drop Earrings",
            "material": "White Gold",
            "karat": "18K",
            "weight": 6.5,
            "price": 4200.00,
            "stock_quantity": 6,
            "description": "Elegant South Sea pearl drop earrings with diamond settings. Sophisticated choice for formal occasions.",
            "image_path": "static/uploads/pearl_earrings_1.jpg",
            "jeweler_idx": 0,
            "category_idxs": [3, 14]  # Earrings, Drop Earrings
        },
    ]
    
    products = []
    for p_data in products_data:
        product = Product(
            jeweler_id=jewelers[p_data["jeweler_idx"]].id,
            name=p_data["name"],
            material=p_data["material"],
            karat=p_data["karat"],
            weight=p_data["weight"],
            price=p_data["price"],
            stock_quantity=p_data["stock_quantity"],
            description=p_data["description"],
            image_path=p_data["image_path"]
        )
        db.add(product)
        db.commit()
        db.refresh(product)
        
        # Add categories
        product_categories = [categories[i] for i in p_data["category_idxs"]]
        product.categories = product_categories
        
        # Add product images
        for i in range(3):  # Add 3 images per product
            image = ProductImage(
                product_id=product.id,
                image_path=f"static/uploads/product_{product.id}_img_{i+1}.jpg",
                display_order=i
            )
            db.add(image)
        
        db.commit()
        products.append(product)
    
    print(f"Created {len(products)} products with images")
    return products

def main():
    print("="*60)
    print("JEWELRY E-COMMERCE DATABASE SEEDER")
    print("="*60)
    
    # Create tables
    print("\nCreating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Tables created.")
    
    # Get database session
    db = SessionLocal()
    
    try:
        # Clear existing data
        clear_database(db)
        
        # Seed data
        users = seed_users(db)
        jewelers = seed_jewelers(db)
        payment_methods = seed_payment_methods(db)
        categories = seed_categories(db)
        products = seed_products(db, jewelers, categories)
        
        print("\n" + "="*60)
        print("SEEDING COMPLETED SUCCESSFULLY!")
        print("="*60)
        print(f"\nSummary:")
        print(f"  - Users: {len(users)}")
        print(f"  - Jewelers: {len(jewelers)}")
        print(f"  - Payment Methods: {len(payment_methods)}")
        print(f"  - Categories: {len(categories)}")
        print(f"  - Products: {len(products)}")
        print(f"\nDefault login credentials:")
        print(f"  Admin: username='admin', password='admin123'")
        print(f"  User:  username='user1', password='user123'")
        print("="*60)
        
    except Exception as e:
        print(f"\nERROR: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    main()
