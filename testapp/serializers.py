from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation

class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = ['id', 'expression', 'result', 'error', 'created_at']
        read_only_fields = ['id', 'result', 'error', 'created_at']

    def validate_expression(self, value):
        """
        Validate the expression to prevent malformed expressions.
        """
        operators = ['+', '-', '*', '/']
        if not value:
            raise serializers.ValidationError("Expression cannot be empty.")

        processed_expression = value
        while '++' in processed_expression:
            processed_expression = processed_expression.replace('++', '+')
        while '--' in processed_expression:
            processed_expression = processed_expression.replace('--', '-')
        while '**' in processed_expression:
            processed_expression = processed_expression.replace('**', '*')
        while '//' in processed_expression:
            processed_expression = processed_expression.replace('//', '/')

        if processed_expression.startswith(tuple(operators)):
            raise serializers.ValidationError("Expression cannot start with an operator.")
        if processed_expression.endswith(tuple(operators)):
             raise serializers.ValidationError("Expression cannot end with an operator.")

        return processed_expression