from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_serializer_valid_data(self):
        data = {'expression': '5+3'}
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        validated_data = serializer.validated_data
        self.assertEqual(validated_data['expression'], '5+3')

    def test_serializer_invalid_data(self):
        data = {'expression': ''}
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('expression', serializer.errors)

        data = {'expression': '+5'}
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('expression', serializer.errors)

        data = {'expression': '5+'}
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('expression', serializer.errors)

    def test_serializer_multiple_operators(self):
        data = {'expression': '5++3'}
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        validated_data = serializer.validated_data
        self.assertEqual(validated_data['expression'], '5+3')

    def test_serializer_create(self):
        data = {'expression': '2+2'}
        serializer = CalculationSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        calculation = serializer.save()
        self.assertEqual(calculation.expression, '2+2')
        self.assertIsNone(calculation.result)
        self.assertIsNone(calculation.error)