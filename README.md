# Learning Center — o'quv markazini boshqarish tizimi

O'quv markazi uchun **Django REST Framework** asosidagi backend API va unga ulangan bitta sahifali veb-interfeys. Tizimda adminlar talabalar, o'qituvchilar, guruhlar va to'lovlarni boshqaradi, o'qituvchilar yo'qlama qilib vazifa beradi, talabalar esa o'z davomati, to'lovlari va vazifalarini ko'radi.

## Imkoniyatlar

| Rol | Nima qila oladi |
|---|---|
| **Admin / Staff** | Talaba, o'qituvchi, guruh, kurs, bo'lim, xona va dars jadvali uchun CRUD; talaba to'lovini saqlash; berilgan davr bo'yicha statistika: yangi qo'shilgan, bitirgan va o'qiyotgan talabalar |
| **O'qituvchi** | O'z guruhlari va ulardagi talabalar ro'yxati, yo'qlama qilish (keldi / sababli / sababsiz), guruhga vazifa berish |
| **Talaba** | Faqat o'zining davomati, to'lovlari va vazifalarini ko'rish |
| **Hamma** | Telefon raqam va parol bilan JWT orqali kirish, OTP kod bilan parolni almashtirish |

## Texnologiyalar

- Python 3.12, **Django 5.2**, **Django REST Framework**
- **JWT** autentifikatsiya (`djangorestframework-simplejwt`), rollarga asoslangan ruxsatlar (`app/permissions.py`)
- **Swagger** hujjatlari (`drf-yasg`)
- Maxsus `User` modeli: telefon raqam bilan kirish (`+998XXXXXXXXX` formatida tekshiriladi)
- SQLite (lokal), Heroku uchun `Procfile`, `gunicorn`, `whitenoise`
- Frontend: kutubxonasiz bitta HTML fayl (`frontend/index.html`)

## Loyiha tuzilmasi

```
app/
  models/        # User, Teacher, Student, GroupStudent, Attendance, Payment, Assignment, OTPCode ...
  serializers/   # DRF serializerlari
  views/         # ViewSet'lar: users, teachers, students, groups, otp ...
  permissions.py # IsAdminOrStaff, IsTeacher, IsStudent, IsTeacherOfGroup
  tests.py       # API integratsion testlari
config/          # Django sozlamalari va URL'lar
frontend/        # Veb-interfeys (index.html)
```

## Ishga tushirish

```bash
python -m venv venv
venv\Scripts\activate          # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # telefon raqam: +998XXXXXXXXX
python manage.py runserver
```

- Swagger: http://127.0.0.1:8000/
- Admin panel: http://127.0.0.1:8000/admin/

**Frontend.** `frontend/index.html` faylini VS Code'ning *Live Server* kengaytmasi bilan oching (manzil `http://127.0.0.1:5500` bo'ladi, CORS shu manzilga ruxsat bergan). Kirish oynasidagi **Server manzili** maydoniga `http://127.0.0.1:8000` yozing.

**Testlar:**
```bash
python manage.py test
```

## Asosiy endpointlar

| Metod | Endpoint | Tavsif |
|---|---|---|
| POST | `/token/`, `/token/refresh/` | JWT token olish va yangilash |
| GET | `/me/` | Joriy foydalanuvchi va uning roli |
| CRUD | `/users/`, `/teachers/`, `/students/`, `/groups/`, `/courses/`, `/departments/`, `/rooms/`, `/tables/`, `/table-types/`, `/days/`, `/parents/` | Admin/Staff uchun boshqaruv |
| POST | `/students/{id}/save_payments/` | To'lovni saqlash |
| POST | `/students/statisics/` | Davr bo'yicha talabalar statistikasi |
| GET | `/students/{id}/attendance/`, `/payments/`, `/assignment/` | Talabaning o'z ma'lumotlari |
| GET | `/teachers/{id}/groups/`, `/teachers/{id}/students/?group=<id>`, `/groups/{id}/students/` | O'qituvchi guruhlari va talabalari |
| POST | `/teachers/{id}/mark_attendance/` | Yo'qlama |
| POST | `/teachers/create_assignment/` | Vazifa berish |
| POST | `/otp/request_otp/`, `/otp/reset_password/` | OTP bilan parolni almashtirish |

To'liq ro'yxat va so'rov namunalari Swagger sahifasida.

## Eslatmalar

- OTP kod hozircha SMS orqali yuborilmaydi, server konsoliga chiqariladi (o'quv loyihasi).
- Ishlab chiqarishda `SECRET_KEY` va `DEBUG_VALUE=False` muhit o'zgaruvchilari orqali beriladi.
