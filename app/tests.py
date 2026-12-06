"""Learning Center API uchun integratsion testlar.

Ishga tushirish:  python manage.py test
"""
from rest_framework.test import APITestCase

from app.models import OTPCode, Teacher, User


class LearningCenterAPITest(APITestCase):
    def login(self, phone, password):
        """Berilgan foydalanuvchi bilan JWT token olib, mijozga o'rnatadi."""
        self.client.credentials()
        r = self.client.post('/token/', {'phone_number': phone, 'password': password}, format='json')
        self.assertEqual(r.status_code, 200, r.content)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + r.json()['access'])

    def setUp(self):
        User.objects.create_superuser('+998900000001', 'Admin123!', username='admin')
        self.login('+998900000001', 'Admin123!')
        post = lambda url, data: self.client.post(url, data, format='json').json()

        self.course = post('/courses/', {'title': 'Python'})
        dep = post('/departments/', {'title': 'IT'})
        room = post('/rooms/', {'title': '101'})
        ttype = post('/table-types/', {'title': 'Toq kunlar'})
        table = post('/tables/', {'start_time': '14:00', 'end_time': '16:00', 'room': room['id'], 'type': ttype['id']})
        # Teacher va guruh ID lari har xil bo'lishi uchun ikkita o'qituvchi yaratiladi
        post('/teachers/', {'user': {'username': 'boshqa', 'phone_number': '+998900000009', 'password': 'Boshqa123!',
                                     'is_teacher': True}, 'departments': [dep['id']], 'course': [self.course['id']]})
        self.teacher = post('/teachers/', {'user': {'username': 'ustoz', 'phone_number': '+998900000002',
                                                    'password': 'Ustoz123!', 'is_teacher': True},
                                           'departments': [dep['id']], 'course': [self.course['id']]})
        self.group = post('/groups/', {'title': 'PY-1', 'course': self.course['id'], 'teacher': [self.teacher['id']],
                                       'table': table['id'], 'start_date': '2026-01-01', 'end_date': '2026-06-01'})
        self.ali = post('/students/', {'user': {'username': 'ali', 'phone_number': '+998900000003',
                                                'password': 'Ali12345!', 'is_student': True},
                                       'group': [self.group['id']], 'is_line': False})
        self.vali = post('/students/', {'user': {'username': 'vali', 'phone_number': '+998900000004',
                                                 'password': 'Vali1234!', 'is_student': True},
                                        'group': [self.group['id']], 'is_line': True})

    def test_swagger_ochiq(self):
        self.client.credentials()
        self.assertEqual(self.client.get('/?format=openapi').status_code, 200)

    def test_admin_tolov_va_statistika(self):
        r = self.client.post(f"/students/{self.ali['id']}/save_payments/",
                             {'amount': '500000', 'date': '2026-02-01', 'is_paid': True}, format='json')
        self.assertEqual(r.status_code, 201)
        r = self.client.post('/students/statisics/', {'start_date': '2020-01-01', 'end_date': '2030-01-01'},
                             format='json')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.json()['current_students']), 2)

    def test_oqituvchini_tahrirlash_kurslarni_saqlaydi(self):
        r = self.client.patch(f"/teachers/{self.teacher['id']}/", {'descriptions': 'Tajribali'}, format='json')
        self.assertEqual(r.status_code, 200)
        courses = list(Teacher.objects.get(id=self.teacher['id']).course.values_list('title', flat=True))
        self.assertEqual(courses, ['Python'])

    def test_oqituvchi_yoqlama_va_vazifa(self):
        self.login('+998900000002', 'Ustoz123!')
        tid, gid = self.teacher['id'], self.group['id']
        self.assertEqual(self.client.get(f'/teachers/{tid}/groups/').status_code, 200)
        r = self.client.get(f'/teachers/{tid}/students/?group={gid}')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.json()), 2)
        r = self.client.post(f'/teachers/{tid}/mark_attendance/',
                             {'group': gid, 'attendance_list': {'present': [self.ali['id']], 'excused': [self.vali['id']]}},
                             format='json')
        self.assertEqual(r.status_code, 201)
        r = self.client.post('/teachers/create_assignment/', {'group': gid, 'title': 'Uy ishi',
                                                              'descriptions': '1-10 masalalar', 'due_date': '2026-03-01'},
                             format='json')
        self.assertEqual(r.status_code, 201)

    def test_oqituvchi_boshqa_oqituvchi_profiliga_kira_olmaydi(self):
        self.login('+998900000002', 'Ustoz123!')
        other = Teacher.objects.get(user__phone_number='+998900000009').id
        self.assertEqual(self.client.get(f'/teachers/{other}/groups/').status_code, 403)

    def test_talaba_faqat_oz_malumotlarini_koradi(self):
        self.login('+998900000003', 'Ali12345!')
        for path in ('attendance', 'payments', 'assignment'):
            self.assertEqual(self.client.get(f"/students/{self.ali['id']}/{path}/").status_code, 200)
            self.assertEqual(self.client.get(f"/students/{self.vali['id']}/{path}/").status_code, 403)
        self.assertEqual(self.client.get(f"/students/{self.ali['id']}/hello/").status_code, 200)

    def test_otp_orqali_parolni_almashtirish(self):
        self.login('+998900000003', 'Ali12345!')
        self.assertEqual(self.client.post('/otp/request_otp/', {'old_password': 'Ali12345!'}, format='json').status_code, 200)
        code = OTPCode.objects.get(user__phone_number='+998900000003').code
        r = self.client.post('/otp/reset_password/', {'code': code, 'new_password': 'Yangi12345!'}, format='json')
        self.assertEqual(r.status_code, 200)
        self.login('+998900000003', 'Yangi12345!')
