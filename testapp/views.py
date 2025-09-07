from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer
import re

class CalculationAPIView(APIView):
    def post(self, request):
        serializer = CalculationSerializer(data=request.data)
        if serializer.is_valid():
            expression = serializer.validated_data['expression']
            try:
                result = self.evaluate_expression(expression)
                if result == "Error: Divide by Zero":
                    serializer.save(result=None, error="Error: Divide by Zero")
                elif result == "Overflow":
                    serializer.save(result=None, error="Overflow")
                else:
                     serializer.save(result=result, error=None)
                return Response(CalculationSerializer(serializer.instance).data, status=status.HTTP_201_CREATED)
            except Exception as e:
                serializer.save(result=None, error=str(e))
                return Response(serializer.data, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request, pk=None):
        if pk is None:
            calculations = Calculation.objects.all()
            serializer = CalculationSerializer(calculations, many=True)
            return Response(serializer.data)
        else:
            try:
                calculation = Calculation.objects.get(pk=pk)
                serializer = CalculationSerializer(calculation)
                return Response(serializer.data)
            except Calculation.DoesNotExist:
                return Response(status=status.HTTP_404_NOT_FOUND)

    def delete(self, request, pk=None):
        try:
            calculation = Calculation.objects.get(pk=pk)
            calculation.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Calculation.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

    def evaluate_expression(self, expression):
        try:
            result = eval(expression)  # Using eval with caution after validation
            if result == float('inf') or result == float('-inf'):
                return "Error: Divide by Zero"
            if abs(result) > 9999999999.0:  # Check for Overflow with 10 digits
                return "Overflow"
            return float(result)
        except ZeroDivisionError:
            return "Error: Divide by Zero"
        except OverflowError:
            return "Overflow"
        except Exception as e:
            return str(e)