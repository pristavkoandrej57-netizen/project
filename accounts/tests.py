from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AccountTests(TestCase):
    def test_register(self):
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'email': 'new@test.by',
            'password1': 'VeryStrong123!',
            'password2': 'VeryStrong123!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_register_duplicate_email(self):
        User.objects.create_user('a', 'dup@test.by', 'StrongPass123')
        self.client.post(reverse('register'), {
            'username': 'b',
            'email': 'dup@test.by',
            'password1': 'VeryStrong123!',
            'password2': 'VeryStrong123!',
        })
        self.assertFalse(User.objects.filter(username='b').exists())

    def test_register_invalid_email(self):
        self.client.post(reverse('register'), {
            'username': 'c',
            'email': 'не-email',
            'password1': 'VeryStrong123!',
            'password2': 'VeryStrong123!',
        })
        self.assertFalse(User.objects.filter(username='c').exists())

    def test_login_logout(self):
        User.objects.create_user('d', 'd@test.by', 'StrongPass123')
        self.assertTrue(self.client.login(username='d', password='StrongPass123'))
        self.client.post(reverse('logout'))
        response = self.client.get(reverse('restaurants:create'))
        self.assertEqual(response.status_code, 302)

    def test_password_reset_sends_email(self):
        User.objects.create_user('e', 'e@test.by', 'StrongPass123')
        self.client.post(reverse('password_reset'), {'email': 'e@test.by'})
        self.assertEqual(len(mail.outbox), 1)