# ERPNext API Documentation Toolkit

أداة لاستخراج وتوثيق جميع endpoints الخاصة بـ ERPNext / Frappe تلقائياً، مع واجهة Swagger UI تفاعلية ومجموعة Postman جاهزة.

---

## المميزات

- مولّد OpenAPI 3.0 تلقائي يستخرج كل DocTypes
- Swagger UI تفاعلي
- Postman Collection جاهز
- يدعم التطبيقات المخصّصة

---

## بنية المشروع
erpnext-api-toolkit/
├── README.md
├── .gitignore
├── scripts/
│   └── generate_openapi.py
├── swagger.html
└── openapi.json

---

## المتطلبات

- Linux (Ubuntu 22 موصى به) أو WSL
- ERPNext / Frappe Bench مثبّت
- Python 3.10+
- Postman (اختياري)

---

## الإعداد الأولي

### 1. استنساخ المستودع

```bash
git clone https://github.com/nrzeqat/erpnext-api-toolkit.git ~/erpnext-api-toolkit
cd ~/erpnext-api-toolkit
```

### 2. نسخ الملفات إلى frappe-bench

```bash
mkdir -p ~/frappe-bench/scripts
cp scripts/generate_openapi.py ~/frappe-bench/scripts/
cp swagger.html ~/frappe-bench/
```

### 3. تعديل اسم الموقع في السكربت

افتح `~/frappe-bench/scripts/generate_openapi.py` وعدّل:

```python
"servers": [
    {"url": "http://YOUR-SITE.local:8000", "description": "Local Dev"}
]
```

### 4. تفعيل CORS

```bash
cd ~/frappe-bench
bench config set-common-config -c allow_cors '"*"'
```

### 5. توليد API Key & Secret

افتح: `http://YOUR-SITE.local:8000/app/user/Administrator`

انزل إلى **API Access** → **Generate Keys** → احفظ الـ Key والـ Secret فوراً.

---

## الاستخدام اليومي

### Terminal 1 — تشغيل bench

```bash
cd ~/frappe-bench
bench start
```

### Terminal 2 — توليد openapi.json

```bash
cd ~/frappe-bench
bench --site YOUR-SITE.local console
```

في console:

```python
exec(open("/home/USER/frappe-bench/scripts/generate_openapi.py").read())
generate()
exit()
```

### Terminal 3 — تشغيل Swagger UI

```bash
cd ~/frappe-bench
python3 -m http.server 8080
```

افتح: `http://localhost:8080/swagger.html`

### المصادقة في Swagger UI

1. اضغط **Authorize 🔓**
2. أدخل: `token YOUR_API_KEY:YOUR_API_SECRET`
3. اضغط **Authorize** ثم **Close**
4. جرّب أي endpoint → **Try it out** → **Execute**

---

## استخدام Postman

### 1. إنشاء Environment

أنشئ Environment باسم `ERPNext Local`:

| Variable | Value |
|----------|-------|
| baseUrl | http://YOUR-SITE.local:8000 |
| base_url | http://127.0.0.1:8000 |
| site | YOUR-SITE.local |
| apiKey | YOUR_API_KEY |
| api_secret | YOUR_API_SECRET |
| auth_token | token {{apiKey}}:{{api_secret}} |

### 2. استيراد openapi.json كـ Spec

- في **SPECS** → **+ Create** → **OpenAPI 3.0**
- غيّر إلى **JSON**
- الصق محتوى openapi.json
- اضغط **Save**

### 3. توليد Collection

- right-click على الـ Specification → **Generate Collection**
- إعدادات:
  - Folder organization: **Tags**
  - Enable optional parameters: **معطّل**
  - Always inherit authentication: **مُفعّل**

### 4. ضبط Authorization على مستوى Collection

- اضغط على اسم الـ Collection
- تبويب **Authorization**:
  - Type: **API Key**
  - Key: `Authorization`
  - Value: `{{auth_token}}`
  - Add to: **Header**

---

## أمثلة Endpoints

### REST API
GET    /api/resource/Customer
GET    /api/resource/Customer/{name}
POST   /api/resource/Customer
PUT    /api/resource/Customer/{name}
DELETE /api/resource/Customer/{name}

### مع فلاتر
GET /api/resource/Customer?fields=["name","customer_name"]&filters=[["customer_group","=","Commercial"]]&limit_page_length=20

### RPC Methods
GET /api/method/frappe.auth.get_logged_user
GET /api/method/frappe.client.get_count?doctype=Customer

---

## استكشاف الأخطاء

### 403 PermissionError
تأكّد من قيمة `auth_token` بالصيغة: `token API_KEY:API_SECRET`

### 500 JSONDecodeError
ألغِ تفعيل optional params في Postman.

### CORS - Failed to fetch
```bash
bench config set-common-config -c allow_cors '"*"'
```
ثم أعد تشغيل bench.

### Port 8000 in use
```bash
pkill -f gunicorn
```

### Authorize dialog فارغ في Swagger
اضغط `Ctrl+Shift+R` لتحديث المتصفح.

---

## تحديث الـ Spec

بعد إضافة DocTypes جديدة:

```bash
bench --site YOUR-SITE.local console
```
```python
exec(open("/home/USER/frappe-bench/scripts/generate_openapi.py").read())
generate()
exit()
```

---

## ملاحظات أمنية

- لا تشارك API Key/Secret في Git العام
- لا تستخدم `allow_cors: "*"` في الإنتاج
- ولّد API Key منفصل لكل مطور

---

## الترخيص

Internal use - IZTechValley