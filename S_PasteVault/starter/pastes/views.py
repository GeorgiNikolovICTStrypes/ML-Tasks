"""Authentication is a completed example. Core exam endpoints remain candidate work."""
from datetime import timedelta, date
from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.exceptions import NotFound
from django.http import Http404 
from django.db.models import Q
from django.db import transaction
from django.utils import timezone
from .serializers import RegistrationSerializer, LoginSerializer,PasteWriteSerializer
from .serializers import PasteResponseSerializer,CommentWriteSerializer
from .models import Paste, Comment, AuditEvent, CommentCreationEvent
from .paginartors import BasicPaginator

class HealthView(APIView):
    permission_classes = [AllowAny]
    def get(self, request):
        return Response({'status': 'ok', 'service': 'pastevault'})

class RegisterView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({'id': user.id, 'username': user.username}, status=status.HTTP_201_CREATED)

class LoginView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(request, **serializer.validated_data)
        if user is None or not user.is_active:
            return Response({'code': 'INVALID_CREDENTIALS', 'detail': 'Invalid username or password.'}, status=401)
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key, 'token_type': 'Token'})

class ExamEndpoint(APIView):
    # Candidates replace this handler with a full endpoint with permissions.
    def get(self, request, *args, **kwargs): return Response({'code': 'NOT_IMPLEMENTED', 'detail': 'Implement GET.'}, status=501)
    def post(self, request, *args, **kwargs): return Response({'code': 'NOT_IMPLEMENTED', 'detail': 'Implement POST.'}, status=501)
    def patch(self, request, *args, **kwargs): return Response({'code': 'NOT_IMPLEMENTED', 'detail': 'Implement PATCH.'}, status=501)
    def delete(self, request, *args, **kwargs): return Response({'code': 'NOT_IMPLEMENTED', 'detail': 'Implement DELETE.'}, status=501)

class PasteListCreateView(ExamEndpoint):
    permission_classes = [IsAuthenticated]
    pagination_class = BasicPaginator

    def post(self, request):
        serializer = PasteWriteSerializer(data = request.data)
        serializer.is_valid(raise_exception= True)
        with transaction.atomic():
            paste = serializer.save(author = request.user)
            AuditEvent.objects.create(actor = request.user, paste_uuid = paste.id,action = "CREATED")
        return Response(serializer.data, status = status.HTTP_201_CREATED)
    
    def get(self, request):
        q = request.query_params.get('q', "")
        mine = request.query_params.get('mine', False)
        paginator = self.pagination_class()
        queryset = Paste.objects.filter(Q(visibility="PUBLIC")&Q(expires_at__gte=timezone.now()))
        if q != "":
            queryset = queryset.filter(title__icontains=q)
        if mine:
            queryset = Paste.objects.filter(author = request.user)
        try:
            queryset = paginator.paginate_queryset(queryset, request, view= self)
        except NotFound:
            return Response([], status = status.HTTP_200_OK)
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(queryset, request , view = self)
        serializer = PasteResponseSerializer(page, many= True)

        return paginator.get_paginated_response(serializer.data)

class PasteDetailView(ExamEndpoint):
    permission_classes = [IsAuthenticated]

    def get(self, request, paste_id):
        try:
            paste = get_object_or_404(Paste, id = paste_id)   
        except Http404:
            return Response({"code": status.HTTP_404_NOT_FOUND, "detail": "Paste with this id does not exist."}, status = status.HTTP_404_NOT_FOUND)
                
        if paste.visibility == "PRIVATE" and request.user != paste.author:
            return Response({"ERROR_CODE":status.HTTP_404_NOT_FOUND, "detail":"You are not allowed to see this paste! Its private."}, status = status.HTTP_404_NOT_FOUND)
        
        if paste.is_expired:
            return Response({"code": status.HTTP_404_NOT_FOUND, "detail": "You cannot read expired pastes"}, status = status.HTTP_403_FORBIDDEN)
        
        serializer = PasteResponseSerializer(paste)        
        return Response(serializer.data, status = status.HTTP_200_OK)

    def patch(self, request, paste_id):
        try:
            paste = get_object_or_404(Paste, id = paste_id)   
        except Http404:
            return Response({"code":status.HTTP_404_NOT_FOUND, "detail": "Paste with this id does not exist."}, status = status.HTTP_404_BAD_REQUEST)
    
        if paste.author_id != request.user.id:
            return Response({"code": status.HTTP_403_FORBIDDEN, "detail":"You cannot edit this paste since you are not the author"}, status = status.HTTP_403_FORBIDDEN)
        
        if paste.is_expired:
            return Response({"code": status.HTTP_404_NOT_FOUND, "detail": "You cannot make changes on expired pastes"}, status = status.HTTP_403_FORBIDDEN)
        
        serializer = PasteWriteSerializer(paste, data = request.data, partial = True)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            serializer.save()
            AuditEvent.objects.create(actor = request.user, paste_uuid = paste.id,action = "UPDATED")
        return Response(serializer.data, status = status.HTTP_200_OK)
    
    def delete(self, request, paste_id):
        try:
            paste = get_object_or_404(Paste, id = paste_id)   
        except Http404:
            return Response({"code":status.HTTP_404_NOT_FOUND, "detail": "Paste with this id does not exist."}, status = status.HTTP_404_NOT_FOUND)
        
        if paste.author_id != request.user.id:
            return Response({"code":status.HTTP_403_FORBIDDEN, "detail": "You cannot delete this paste since you are not the author"}, status = status.HTTP_403_FORBIDDEN)
        
        with transaction.atomic():
            AuditEvent.objects.create(actor = request.user, paste_uuid = paste.id,action = "DELETED")
            paste.delete()
        
        return Response({"message":"Successfully deleted paste"},status = status.HTTP_204_NO_CONTENT)

class PasteCommentsView(ExamEndpoint):
    permission_classes = [IsAuthenticated]

    def get(self, request, paste_id):
        try:
            paste = get_object_or_404(Paste, id = paste_id)   
        except Http404:
            return Response({"code":status.HTTP_404_NOT_FOUND, "detail": "Paste with this id does not exist."}, status = status.HTTP_404_NOT_FOUND)
            
        comments = CommentWriteSerializer(paste.comments.all(), many=True)
        return Response(comments.data)
    
    def post(self, request, paste_id):
        serializer = CommentWriteSerializer(data = request.data)
        serializer.is_valid(raise_exception=True)
        try:
            paste = get_object_or_404(Paste, id = paste_id)   
        except Http404:
            return Response({"code":status.HTTP_404_NOT_FOUND, "detail": "Paste with this id does not exist."}, status = status.HTTP_404_NOT_FOUND)
        
        if paste.visibility == "PRIVATE" and paste.author != request.user:
            return Response({"code":status.HTTP_403_FORBIDDEN, "detail": "You can't comment on private posts!"}, status = status.HTTP_403_FORBIDDEN)

        if paste.is_expired:
            return Response({"code": status.HTTP_404_NOT_FOUND, "detail": "You cannot comment on expired pastes"}, status = status.HTTP_404_NOT_FOUND)
        
        user = request.user
        with transaction.atomic():
            comment = serializer.save(author = user, paste = paste)
            CommentCreationEvent.objects.create(actor = user, comment_id_snapshot = comment.id)
        return Response(serializer.data, status = status.HTTP_200_OK)
    
class CommentDetailView(ExamEndpoint):
    permission_classes = [IsAuthenticated]
    def delete(self, request, comment_id):
        try :
            comment = get_object_or_404(Comment, id = comment_id)
        except Http404:
            return Response({"code": status.HTTP_404_NOT_FOUND, "detail": "Comment with this id does not exist."}, status = status.HTTP_404_NOT_FOUND)

        if comment.author != request.user:
            return Response({"code": status.HTTP_403_FORBIDDEN, "detail":"You cannot delete this paste since you are not the author"}, status = status.HTTP_403_FORBIDDEN)

        comment.delete()
        return Response({"message": "Comment deleted successfully"}, status = status.HTTP_204_NO_CONTENT)

class DailyReportView(ExamEndpoint): 
    permission_classes = [IsAuthenticated]
    def get(self, request):
        from_date_string = request.query_params.get('from')
        to_date_string = request.query_params.get('to')
        from_date = date.fromisoformat(from_date_string)
        to_date = date.fromisoformat(to_date_string)
        if (to_date-from_date).days > 31:
            return Response({"code": status.HTTP_400_BAD_REQUEST, "detail" :"Date range can be up to 31 days"}, status = status.HTTP_400_BAD_REQUEST)
        curr_date = from_date
        days = []
        print(curr_date,to_date)
        print(curr_date<to_date)
        while curr_date<=to_date:
            posts_created = AuditEvent.objects.filter(Q(action = "CREATED") & Q(created_at__date = curr_date)).count()
            comments_created = CommentCreationEvent.objects.filter(created_at__date = curr_date).count()
            days.append({"date":curr_date, "posts_created":posts_created, "comments_created":comments_created})
            curr_date+=timedelta(days=1)

        return Response({"from":from_date, "to":to_date, "timezone":"UTC", "days":days}, status = status.HTTP_200_OK)
        

