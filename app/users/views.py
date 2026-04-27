from django.shortcuts import render
from django.db import IntegrityError
from datetime import datetime, timedelta
from django.contrib.auth import login

from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer, TokenRefreshSerializer
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.settings import api_settings as jwt_settings
from .serializers import RegisterSerializer
from .models import Token
from django.contrib.auth.models import User


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        return self.create(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        try:
            serializer = self.get_serializer(data=request.data)
            if serializer.is_valid():
                try:
                    user = serializer.save()
                    # Generate JWT tokens for the new user
                    token_serializer = TokenObtainPairSerializer(data={
                        'username': user.username,
                        'password': serializer.validated_data['password']
                    })
                    token_serializer.is_valid(raise_exception=True)
                    tokens = token_serializer.validated_data
                    
                    # Calculate expiration time (default is 5 minutes for access, 1 day for refresh)
                    access_expires_at = datetime.now() + timedelta(minutes=5)
                    refresh_expires_at = datetime.now() + timedelta(days=1)
                    
                    # Save tokens to database
                    Token.objects.create(
                        user=user,
                        access_token=tokens['access'],
                        refresh_token=tokens['refresh'],
                        expires_at=access_expires_at  # Using access token expiration
                    )
                    
                    headers = self.get_success_headers(serializer.data)
                    return Response(
                        {
                            'success': True,
                            'message': 'User created successfully',
                            'data': serializer.data,
                            'tokens': {
                                'access': tokens['access'],
                                'refresh': tokens['refresh']
                            }
                        },
                        status=status.HTTP_201_CREATED,
                        headers=headers
                    )
                except IntegrityError as e:
                    return Response(
                        {
                            'success': False,
                            'message': 'Username or email already exists',
                            'errors': {'detail': str(e)}
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )
            else:
                return Response(
                    {
                        'success': False,
                        'message': 'Validation failed',
                        'errors': serializer.errors
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
        except Exception as e:
            return Response(
                {
                    'success': False,
                    'message': f'Server error: {str(e)}',
                    'errors': {}
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class TokenObtainPairWithSaveView(TokenObtainPairView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tokens = serializer.validated_data
        user = serializer.user

        access_expires_at = datetime.now() + jwt_settings.ACCESS_TOKEN_LIFETIME
        Token.objects.create(
            user=user,
            access_token=tokens['access'],
            refresh_token=tokens['refresh'],
            expires_at=access_expires_at
        )

        return Response(
            {
                'success': True,
                'message': 'Login successful',
                'tokens': {
                    'access': tokens['access'],
                    'refresh': tokens['refresh']
                }
            },
            status=status.HTTP_200_OK
        )


class TokenRefreshWithSaveView(TokenRefreshView):
    serializer_class = TokenRefreshSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tokens = serializer.validated_data
        refresh_token = request.data.get('refresh')
        user = None
        token_obj = None

        if refresh_token:
            try:
                refresh = RefreshToken(refresh_token)
                user_id = refresh.get('user_id')
                if user_id:
                    user = User.objects.filter(id=user_id).first()
                    token_obj = Token.objects.filter(
                        user=user,
                        refresh_token=refresh_token,
                        is_active=True
                    ).first()
            except Exception:
                user = None
                token_obj = None

        if user:
            access_expires_at = datetime.now() + jwt_settings.ACCESS_TOKEN_LIFETIME
            if token_obj:
                token_obj.access_token = tokens['access']
                token_obj.expires_at = access_expires_at
                token_obj.save(update_fields=['access_token', 'expires_at'])
            else:
                Token.objects.create(
                    user=user,
                    access_token=tokens['access'],
                    refresh_token=refresh_token,
                    expires_at=access_expires_at
                )

        return Response(tokens, status=status.HTTP_200_OK)
