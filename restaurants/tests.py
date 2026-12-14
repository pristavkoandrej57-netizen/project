from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Cuisine, Restaurant, Review

User = get_user_model()


class BaseTestCase(TestCase):
    """Общие данные, которые создаются перед каждым тестом."""

    def setUp(self):
        self.user = User.objects.create_user('anna', 'anna@test.by', 'StrongPass123')
        self.other = User.objects.create_user('boris', 'boris@test.by', 'StrongPass123')
        self.cuisine = Cuisine.objects.create(name='Итальянская')
        self.restaurant = Restaurant.objects.create(
            name='Пиццерия Рома',
            description='Отличная пицца из дровяной печи, уютно.',
            address='ул. Ленина, 1',
            cuisine=self.cuisine,
            author=self.user,
        )


class RestaurantTests(BaseTestCase):
    def test_list_page_opens(self):
        response = self.client.get(reverse('restaurants:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Пиццерия Рома')

    def test_search(self):
        Restaurant.objects.create(
            name='Суши Мастер', description='Свежие роллы каждый день.',
            address='пр. Мира, 5', cuisine=self.cuisine, author=self.user,
        )
        response = self.client.get(reverse('restaurants:list'), {'q': 'Суши'})
        self.assertContains(response, 'Суши Мастер')
        self.assertNotContains(response, 'Пиццерия Рома')

    def test_pagination(self):
        for i in range(8):
            Restaurant.objects.create(
                name=f'Кафе {i}', description='Описание кафе для теста.',
                address='Адрес', cuisine=self.cuisine, author=self.user,
            )
        response = self.client.get(reverse('restaurants:list'))
        self.assertEqual(len(response.context['restaurants']), 6)
        response = self.client.get(reverse('restaurants:list'), {'page': 2})
        self.assertEqual(response.status_code, 200)

    def test_create_requires_login(self):
        response = self.client.get(reverse('restaurants:create'))
        self.assertEqual(response.status_code, 302)

    def test_create_restaurant(self):
        self.client.login(username='anna', password='StrongPass123')
        response = self.client.post(reverse('restaurants:create'), {
            'name': 'Новый ресторан',
            'cuisine': self.cuisine.pk,
            'price_level': 2,
            'address': 'ул. Тестовая, 3',
            'description': 'Хорошее описание нового ресторана.',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Restaurant.objects.filter(name='Новый ресторан').exists())

    def test_create_validation_error(self):
        self.client.login(username='anna', password='StrongPass123')
        response = self.client.post(reverse('restaurants:create'), {
            'name': 'A',
            'cuisine': self.cuisine.pk,
            'price_level': 2,
            'address': 'Адрес',
            'description': 'коротко',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Restaurant.objects.filter(name='A').exists())

    def test_only_author_can_edit(self):
        self.client.login(username='boris', password='StrongPass123')
        response = self.client.get(reverse('restaurants:update', args=[self.restaurant.pk]))
        self.assertEqual(response.status_code, 403)

    def test_author_can_delete(self):
        self.client.login(username='anna', password='StrongPass123')
        self.client.post(reverse('restaurants:delete', args=[self.restaurant.pk]))
        self.assertFalse(Restaurant.objects.filter(pk=self.restaurant.pk).exists())


class ReviewTests(BaseTestCase):
    def test_add_review(self):
        self.client.login(username='boris', password='StrongPass123')
        self.client.post(
            reverse('restaurants:review_create', args=[self.restaurant.pk]),
            {'rating': 5, 'text': 'Очень вкусно, рекомендую!'},
        )
        self.assertEqual(Review.objects.count(), 1)

    def test_short_review_rejected(self):
        self.client.login(username='boris', password='StrongPass123')
        self.client.post(
            reverse('restaurants:review_create', args=[self.restaurant.pk]),
            {'rating': 5, 'text': 'ок'},
        )
        self.assertEqual(Review.objects.count(), 0)

    def test_second_review_not_allowed(self):
        Review.objects.create(
            restaurant=self.restaurant, author=self.other, rating=4, text='Первый отзыв здесь',
        )
        self.client.login(username='boris', password='StrongPass123')
        self.client.post(
            reverse('restaurants:review_create', args=[self.restaurant.pk]),
            {'rating': 3, 'text': 'Второй отзыв пытаюсь'},
        )
        self.assertEqual(Review.objects.count(), 1)

    def test_average_rating(self):
        Review.objects.create(
            restaurant=self.restaurant, author=self.user, rating=5, text='Отлично-преотлично',
        )
        Review.objects.create(
            restaurant=self.restaurant, author=self.other, rating=3, text='Нормально вполне',
        )
        response = self.client.get(reverse('restaurants:detail', args=[self.restaurant.pk]))
        self.assertEqual(response.context['restaurant'].avg_rating, 4)