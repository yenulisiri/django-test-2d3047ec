from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_model_creation(self):
        calculation = Calculation.objects.create(expression='2+2', result=4)
        self.assertEqual(calculation.expression, '2+2')
        self.assertEqual(calculation.result, 4)
        self.assertIsNone(calculation.error)

    def test_model_string_representation(self):
        calculation = Calculation.objects.create(expression='5*5')
        self.assertEqual(str(calculation), '5*5')
            
    def test_model_validation(self):
        calculation = Calculation(expression='') # Empty expression
        with self.assertRaises(Exception):
            calculation.full_clean()

        calculation = Calculation(expression='valid expression') # Valid expression
        try:
            calculation.full_clean()
        except ValidationError:
            self.fail("ValidationError raised when it shouldn't have")

        calculation = Calculation(expression='a' * 256) # expression too long
        with self.assertRaises(Exception):
            calculation.full_clean()
    
    def test_null_values(self):
        calculation = Calculation.objects.create(expression='10/0', result=None, error="Division by zero")
        self.assertIsNone(calculation.result)
        self.assertEqual(calculation.error, "Division by zero")