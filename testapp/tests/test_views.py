from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculation_list_url = reverse('calculation-list')

    def test_get_endpoint(self):
        Calculation.objects.create(expression='2+2', result=4)
        response = self.client.get(self.calculation_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['expression'], '2+2')
        self.assertEqual(response.data[0]['result'], 4.0)

    def test_get_endpoint_detail(self):
        calculation = Calculation.objects.create(expression='3*3', result=9)
        detail_url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['expression'], '3*3')
        self.assertEqual(response.data['result'], 9.0)

    def test_get_endpoint_detail_not_found(self):
        detail_url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_post_endpoint_success(self):
        data = {'expression': '5+3'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['expression'], '5+3')
        self.assertEqual(response.data['result'], 8.0)
        self.assertIsNone(response.data['error'])

    def test_post_endpoint_divide_by_zero(self):
        data = {'expression': '10/0'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['expression'], '10/0')
        self.assertIsNone(response.data['result'])
        self.assertEqual(response.data['error'], 'Error: Divide by Zero')

    def test_post_endpoint_overflow(self):
        data = {'expression': '9999999999 * 9999999999'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['expression'], '9999999999 * 9999999999')
        self.assertIsNone(response.data['result'])
        self.assertEqual(response.data['error'], 'Overflow')

    def test_post_endpoint_invalid_expression(self):
        data = {'expression': '+5'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('expression', response.data)

    def test_delete_endpoint(self):
        calculation = Calculation.objects.create(expression='1+1', result=2)
        delete_url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.delete(delete_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        with self.assertRaises(Calculation.DoesNotExist):
            Calculation.objects.get(pk=calculation.pk)

    def test_delete_endpoint_not_found(self):
        delete_url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.delete(delete_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)