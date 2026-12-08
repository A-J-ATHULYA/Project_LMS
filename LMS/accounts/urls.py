
from django.urls import path
from .views import RegisterView,VerifyOTPView,LoginView, StudentProfileView, SelectClassView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('verify-otp/', VerifyOTPView.as_view(), name='verify-otp'),
    path('login/', LoginView.as_view(), name='login'),
    path('student/profile/', StudentProfileView.as_view(), name='student-profile'),
    path('select-class/', SelectClassView.as_view(), name='select-class'),
]
