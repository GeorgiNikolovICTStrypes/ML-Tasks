from django.urls import path
from .views import (HealthView, RegisterView, LoginView, PasteListCreateView,
                    PasteDetailView, PasteCommentsView, CommentDetailView, DailyReportView)
urlpatterns = [
    path('health', HealthView.as_view()),
    path('api/v1/auth/register', RegisterView.as_view()),
    path('api/v1/auth/login', LoginView.as_view()),
    path('api/v1/pastes', PasteListCreateView.as_view()),
    path('api/v1/pastes/<uuid:paste_id>', PasteDetailView.as_view()),
    path('api/v1/pastes/<uuid:paste_id>/comments', PasteCommentsView.as_view()),
    path('api/v1/comments/<int:comment_id>', CommentDetailView.as_view()),
    path('api/v1/analytics/daily', DailyReportView.as_view()),
]
