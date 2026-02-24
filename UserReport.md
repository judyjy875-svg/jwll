# تقرير مشروع منصة المجوهرات والتصميم الذكي

## نظرة عامة على المشروع

تم بناء هذا المشروع كنظام خلفية متكامل لمنصة تجارة إلكترونية للمجوهرات مع ميزة التصميم بالذكاء الاصطناعي.

### التقنيات المستخدمة
- **الإطار**: FastAPI (Python)
- **قاعدة البيانات**: MySQL (XAMPP)
- **ORM**: SQLAlchemy مع Pydantic للتحقق من البيانات
- **الذكاء الاصطناعي**: Google Gemini API
- **المصادقة**: JWT (JSON Web Tokens)

## هيكل المشروع

```
jewelry-ecommerce-api/
├── main.py                 # نقطة الدخول الرئيسية
├── database.py             # إعدادات قاعدة البيانات
├── seeder.py              # ملف تعبئة البيانات الابتدائية
├── requirements.txt       # المتطلبات
├── .env.example          # مثال على متغيرات البيئة
├── .gitignore           # ملفات Git المستبعدة
├── models/              # نماذج قاعدة البيانات
│   └── __init__.py
├── schemas/             # مخططات Pydantic
│   └── __init__.py
├── routers/             # مسارات API
│   ├── __init__.py
│   ├── auth.py         # المصادقة
│   ├── ecommerce.py    # التجارة الإلكترونية
│   ├── admin.py        # لوحة التحكم
│   └── ai_design.py    # التصميم بالذكاء الاصطناعي
└── static/             # الملفات الثابتة
    ├── generated_designs/  # التصاميم المولدة
    ├── uploads/           # ملفات المنتجات
    └── qr_codes/          # أكواد QR للدفع
```

## نماذج قاعدة البيانات (12 جدول)

1. **Users** - المستخدمين
2. **Jewelers** - الصائغين/المتاجر
3. **Payment_Methods** - طرق الدفع
4. **Categories** - الفئات
5. **Products** - المنتجات
6. **Product_Images** - صور المنتجات
7. **Product_Categories** - علاقة M:N بين المنتجات والفئات
8. **Carts** - سلة التسوق
9. **Cart_Items** - عناصر السلة
10. **Orders** - الطلبات
11. **Order_Items** - عناصر الطلب
12. **User_Generated_Designs** - التصاميم المولدة
13. **Design_Requests** - طلبات التصميم

## إعداد قاعدة البيانات MySQL (XAMPP)

### الخطوة 1: تشغيل XAMPP
1. قم بتشغيل XAMPP Control Panel
2. ابدأ خدمة Apache
3. ابدأ خدمة MySQL
4. تأكد من أن MySQL تعمل على المنفذ 3306

### الخطوة 2: إنشاء قاعدة البيانات
1. افتح المتصفح وانتقل إلى: `http://localhost/phpmyadmin`
2. انقر على "New" لإنشاء قاعدة بيانات جديدة
3. أدخل اسم قاعدة البيانات: `jewelry_db`
4. اختر الترميز: `utf8mb4_unicode_ci`
5. انقر على "Create"

### الخطوة 3: التحقق من الاتصال
- المستخدم الافتراضي: `root`
- كلمة المرور: (فارغة - لا شيء)
- المنفذ: `3306`
- المضيف: `localhost`

## تثبيت المتطلبات

### الخطوة 1: إنشاء بيئة افتراضية
```bash
python -m venv venv
```

### الخطوة 2: تفعيل البيئة الافتراضية

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### الخطوة 3: تثبيت الحزم
```bash
pip install -r requirements.txt
```

### قائمة المتطلبات الرئيسية:
- fastapi==0.109.0
- uvicorn[standard]==0.27.0
- sqlalchemy==2.0.25
- pymysql==1.1.0
- pydantic==2.5.3
- python-jose[cryptography]==3.3.0
- passlib[bcrypt]==1.7.4
- google-generativeai==0.3.2
- pillow==10.2.0

## ملف إعدادات البيئة (.env)

قم بإنشاء ملف `.env` في المجلد الرئيسي:

```env
# Database Configuration
DATABASE_URL=mysql+pymysql://root:@localhost:3306/jewelry_db

# JWT Secret Key
SECRET_KEY=your-super-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Google Gemini API Key
GEMINI_API_KEY=your-google-gemini-api-key-here

# Application Settings
APP_NAME=Jewelry AI E-Commerce API
DEBUG=true
```

**ملاحظة**: احصل على مفتاح Gemini API من: https://makersuite.google.com/app/apikey

## تشغيل ملف التعبئة (Seeder)

بعد إعداد قاعدة البيانات:

```bash
python seeder.py
```

### البيانات التي يتم إنشاؤها:
- 5 مستخدمين (admin + 4 مستخدمين)
- 3 صائغين
- 2 طريقة دفع
- 13 فئة (4 رئيسية + 9 فرعية)
- 10 منتجات مع صور

### بيانات تسجيل الدخول الافتراضية:
- **المسؤول**: username=`admin`, password=`admin123`
- **مستخدم**: username=`user1`, password=`user123`

## تشغيل خادم FastAPI

### الطريقة 1: باستخدام Uvicorn مباشرة
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### الطريقة 2: باستخدام Python
```bash
python main.py
```

### الوصول إلى الخادم:
- **API**: http://localhost:8000
- **التوثيق**: http://localhost:8000/docs
- **التوثيق البديل**: http://localhost:8000/redoc

## نقاط نهاية API الرئيسية

### المصادقة (/api/auth)
| النقطة | الطريقة | الوصف |
|--------|---------|-------|
| `/api/auth/register` | POST | تسجيل مستخدم جديد |
| `/api/auth/login` | POST | تسجيل الدخول |
| `/api/auth/me` | GET | معلومات المستخدم الحالي |

### التجارة الإلكترونية (/api/ecommerce)
| النقطة | الطريقة | الوصف |
|--------|---------|-------|
| `/api/ecommerce/products` | GET | قائمة المنتجات مع الفلاتر |
| `/api/ecommerce/products/{id}` | GET | تفاصيل منتج واحد |
| `/api/ecommerce/cart` | GET | عرض سلة التسوق |
| `/api/ecommerce/cart/items` | POST | إضافة للسلة |
| `/api/ecommerce/checkout` | POST | إتمام الشراء |
| `/api/ecommerce/orders` | GET | طلباتي |

### لوحة التحكم (/api/admin)
| النقطة | الطريقة | الوصف |
|--------|---------|-------|
| `/api/admin/products` | CRUD | إدارة المنتجات |
| `/api/admin/categories` | CRUD | إدارة الفئات |
| `/api/admin/jewelers` | CRUD | إدارة الصائغين |
| `/api/admin/orders` | GET | جميع الطلبات |
| `/api/admin/design-requests` | GET | طلبات التصميم |

### الذكاء الاصطناعي (/api/ai)
| النقطة | الطريقة | الوصف |
|--------|---------|-------|
| `/api/ai/generate-design` | POST | توليد تصميم بالذكاء الاصطناعي |
| `/api/ai/my-designs` | GET | تصاميمي المولدة |
| `/api/ai/design-requests` | POST | إرسال طلب تصميم |

## دليل الاتصال من الواجهة الأمامية (HTML/JS)

### 1. تسجيل الدخول واحصل على Token
```javascript
// تسجيل الدخيل
async function login(username, password) {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    
    const response = await fetch('http://localhost:8000/api/auth/login', {
        method: 'POST',
        body: formData
    });
    
    const data = await response.json();
    localStorage.setItem('token', data.access_token);
    return data;
}
```

### 2. استخدام Token في الطلبات
```javascript
// الحصول على المنتجات
async function getProducts() {
    const token = localStorage.getItem('token');
    
    const response = await fetch('http://localhost:8000/api/ecommerce/products', {
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${token}`
        }
    });
    
    return await response.json();
}
```

### 3. توليد تصميم بالذكاء الاصطناعي
```javascript
// توليد تصميم
async function generateDesign(designOptions) {
    const token = localStorage.getItem('token');
    
    const response = await fetch('http://localhost:8000/api/ai/generate-design', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
            type: "Ring",
            color: "Yellow",
            shape: "Round",
            material: "Gold",
            karat: "18k",
            gemstone_type: "Diamond",
            gemstone_color: "Clear"
        })
    });
    
    const data = await response.json();
    // data.image_url = رابط الصورة المولدة
    // data.design_id = معرف التصميم
    return data;
}
```

### 4. إضافة منتج للسلة
```javascript
// إضافة للسلة
async function addToCart(productId, quantity) {
    const token = localStorage.getItem('token');
    
    const response = await fetch('http://localhost:8000/api/ecommerce/cart/items', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
            product_id: productId,
            quantity: quantity
        })
    });
    
    return await response.json();
}
```

### 5. إتمام الشراء
```javascript
// إتمام الشراء
async function checkout(paymentMethodId, shippingAddress) {
    const token = localStorage.getItem('token');
    
    const response = await fetch('http://localhost:8000/api/ecommerce/checkout', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
            payment_method_id: paymentMethodId,
            shipping_address: shippingAddress,
            transfer_receipt: null
        })
    });
    
    return await response.json();
}
```

## معلمات توليد التصميم بالذكاء الاصطناعي

### الحقول المطلوبة:
```json
{
    "type": "Ring | Necklace | Bracelet | Earring",
    "color": "Yellow | White | Rose",
    "shape": "Round | Oval | Square | Heart",
    "material": "Gold | Silver | Platinum",
    "karat": "18k | 21k | 24k",
    "gemstone_type": "Diamond | Ruby | Sapphire | Emerald | None",
    "gemstone_color": "Clear | Red | Blue | Green | White"
}
```

## ملاحظات هامة

### CORS
تم تفعيل CORS للسماح بالطلبات من أي مصدر (`*`) لتسهيل التطوير مع واجهة أمامية HTML/JS.

### الملفات الثابتة
- المنتجات: `/static/uploads/`
- التصاميم المولدة: `/static/generated_designs/`
- أكواد QR: `/static/qr_codes/`

### الأمان
- يجب تغيير `SECRET_KEY` في الإنتاج
- استخدم HTTPS في البيئة الإنتاجية
- قم بتقييد CORS في الإنتاج

### حل المشكلات الشائعة

**مشكلة: لا يمكن الاتصال بقاعدة البيانات**
- تأكد من تشغيل XAMPP MySQL
- تحقق من صحة `DATABASE_URL`
- تأكد من وجود قاعدة البيانات `jewelry_db`

**مشكلة: خطأ في استيراد المكتبات**
```bash
pip install --upgrade -r requirements.txt
```

**مشكلة: مفتاح Gemini API غير صالح**
- احصل على مفتاح جديد من Google AI Studio
- تأكد من تفعيل واجهة برمجة التطبيقات

## ملخص المشروع

تم إنشاء نظام خلفي متكامل يتضمن:
- ✅ 12 نموذج قاعدة بيانات مع العلاقات
- ✅ نظام مصادقة JWT كامل
- ✅ نظام سلة تسوق وطلبات
- ✅ لوحة تحكم للمسؤولين
- ✅ تكامل مع Google Gemini API للتصميم الذكي
- ✅ CORS مفعّل للواجهات الأمامية
- ✅ ملف تعبئة للبيانات الابتدائية
- ✅ توثيق تفاعلي (Swagger UI)
