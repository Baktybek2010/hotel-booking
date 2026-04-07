from django.shortcuts import render
from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework.exceptions import ValidationError
from .models import Room, Booking
from .serializers import RoomSerializer, BookingSerializer, RegisterSerializer
from django.utils.dateparse import parse_date
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages

# регистрация
def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Пользователь создан! Можешь войти.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'signup.html', {'form': form})

# вход
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('rooms_list')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})



# ===========================
# Функция для отображения комнаты в HTML
# ===========================
def rooms_view(request):
    rooms = Room.objects.all()
    return render(request, 'rooms.html', {'rooms': rooms})


# ===========================
# Room API
# ===========================
class RoomViewSet(viewsets.ModelViewSet):
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    permission_classes = [permissions.AllowAny]

    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['price_per_night', 'capacity']

    def get_queryset(self):
        queryset = Room.objects.all()
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        capacity = self.request.query_params.get('capacity')

        if min_price:
            queryset = queryset.filter(price_per_night__gte=min_price)
        if max_price:
            queryset = queryset.filter(price_per_night__lte=max_price)
        if capacity:
            queryset = queryset.filter(capacity=capacity)

        return queryset

    @action(detail=False, methods=['get'])
    def available(self, request):
        start = request.query_params.get('start')
        end = request.query_params.get('end')

        if not start or not end:
            return Response({"error": "Укажите start и end даты"}, status=400)

        start_date = parse_date(start)
        end_date = parse_date(end)

        booked_rooms = Booking.objects.filter(
            start_date__lt=end_date,
            end_date__gt=start_date
        ).values_list('room_id', flat=True)

        rooms = Room.objects.exclude(id__in=booked_rooms)
        serializer = self.get_serializer(rooms, many=True)
        return Response(serializer.data)


# ===========================
# Booking API
# ===========================
class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Пользователь видит только свои брони
        return Booking.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        room = serializer.validated_data['room']
        start_date = serializer.validated_data['start_date']
        end_date = serializer.validated_data['end_date']

        # Проверка, что комната свободна
        is_booked = Booking.objects.filter(
            room=room,
            start_date__lt=end_date,
            end_date__gt=start_date
        ).exists()

        if is_booked:
            raise ValidationError("Комната уже занята на эти даты")

        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        booking = self.get_object()
        booking.delete()
        return Response({"message": "Бронь отменена"})


# ===========================
# Регистрация пользователя
# ===========================
class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Пользователь создан"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)