from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from .models import User
from .serializers import UserCreateSerializer, UserLoginSerializer, UserResponseSerializer

# OAuth2 imports
from django.contrib.auth.models import User as DjangoUser
from oauth2_provider.models import Application, AccessToken, RefreshToken
from oauth2_provider.settings import oauth2_settings
from oauthlib.common import generate_token
from datetime import timedelta
from django.utils import timezone


def create_oauth_token(username, custom_user_id):
    """Helper function to create OAuth2 tokens"""
    # Get or create a Django User for OAuth (linked to custom user)
    django_user, created = DjangoUser.objects.get_or_create(
        username=username,
        defaults={'email': f'{username}@example.com'}
    )
    
    # Get or create OAuth2 application
    app, created = Application.objects.get_or_create(
        name='Default App',
        defaults={
            'user': django_user,
            'client_type': Application.CLIENT_CONFIDENTIAL,
            'authorization_grant_type': Application.GRANT_PASSWORD,
        }
    )
    
    # Delete old tokens for this user
    AccessToken.objects.filter(user=django_user).delete()
    RefreshToken.objects.filter(user=django_user).delete()
    
    # Create access token
    expires = timezone.now() + timedelta(seconds=oauth2_settings.ACCESS_TOKEN_EXPIRE_SECONDS)
    access_token = AccessToken.objects.create(
        user=django_user,
        application=app,
        token=generate_token(),
        expires=expires,
        scope=f'read write user_id:{custom_user_id}'  # Store custom user ID in scope
    )
    
    # Create refresh token
    refresh_token = RefreshToken.objects.create(
        user=django_user,
        application=app,
        token=generate_token(),
        access_token=access_token
    )
    
    return {
        'access_token': access_token.token,
        'refresh_token': refresh_token.token,
        'token_type': 'Bearer',
        'expires_in': oauth2_settings.ACCESS_TOKEN_EXPIRE_SECONDS,
        'scope': 'read write'
    }


def get_custom_user_from_token(request):
    """Get custom User from OAuth token"""
    # Get the OAuth user
    oauth_user = request.user
    
    # Find the custom user by username
    try:
        custom_user = User.objects.get(username=oauth_user.username)
        return custom_user
    except User.DoesNotExist:
        return None


@api_view(['POST'])
@permission_classes([AllowAny])  # Public endpoint
def register(request):
    """Register - No authentication required"""
    serializer = UserCreateSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response({'detail': 'Invalid data'}, status=400)
    
    username = serializer.validated_data['username']
    password = serializer.validated_data['password']
    
    if User.objects.filter(username=username).exists():
        return Response({'detail': 'User already exists'}, status=409)
    
    user = User(username=username)
    user.set_password(password)
    user.save()
    
    # Create OAuth2 token
    token_data = create_oauth_token(username, user.id)
    
    return Response({
        'message': 'User created successfully',
        'id': user.id,
        'token': token_data
    }, status=201)


@api_view(['POST'])
@permission_classes([AllowAny])  # Public endpoint
def login(request):
    """Login - No authentication required"""
    serializer = UserLoginSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response({'detail': 'Invalid data'}, status=400)
    
    username = serializer.validated_data['username']
    password = serializer.validated_data['password']
    
    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return Response({'detail': 'Invalid username or password'}, status=401)
    
    if not user.check_password(password):
        return Response({'detail': 'Invalid username or password'}, status=401)
    
    # Create OAuth2 token
    token_data = create_oauth_token(username, user.id)
    
    return Response({
        'message': 'Login successful',
        'token': token_data
    }, status=200)


@api_view(['POST'])
@permission_classes([IsAuthenticated])  # Requires token
def logout(request):
    """Logout - Requires authentication"""
    # Delete user's tokens
    AccessToken.objects.filter(user=request.user).delete()
    RefreshToken.objects.filter(user=request.user).delete()
    
    return Response({'message': 'Logout successful'}, status=200)


@api_view(['GET'])
@permission_classes([IsAuthenticated])  # Requires token
def get_user(request, user_id):
    """Get user - Requires authentication"""
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({'detail': 'User not found'}, status=404)
    
    data = {'id': user.id, 'username': user.username}
    return Response(data, status=200)


@api_view(['GET'])
@permission_classes([IsAuthenticated])  # Requires token
def get_current_user(request):
    """Get current authenticated user"""
    custom_user = get_custom_user_from_token(request)
    
    if not custom_user:
        return Response({'detail': 'User not found'}, status=404)
    
    data = {'id': custom_user.id, 'username': custom_user.username}
    return Response(data, status=200)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])  # Requires token
def update_user(request, user_id):
    """Update user - Requires authentication"""
    # Get the authenticated custom user
    custom_user = get_custom_user_from_token(request)
    
    if not custom_user:
        return Response({'detail': 'User not found'}, status=404)
    
    # Users can only update their own profile
    if custom_user.id != user_id:
        return Response({'detail': 'You can only update your own profile'}, status=403)
    
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({'detail': 'User not found'}, status=404)
    
    username = request.data.get('username')
    password = request.data.get('password')
    
    if username:
        # Check if username is already taken
        if User.objects.filter(username=username).exclude(id=user_id).exists():
            return Response({'detail': 'Username already taken'}, status=400)
        user.username = username
        
        # Update Django user username too
        django_user = request.user
        django_user.username = username
        django_user.save()
    
    if password:
        user.set_password(password)
    
    user.save()
    
    return Response({
        'message': 'User updated',
        'id': user.id,
        'username': user.username
    }, status=200)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])  # Requires token
def delete_user(request, user_id):
    """Delete user - Requires authentication"""
    # Get the authenticated custom user
    custom_user = get_custom_user_from_token(request)
    
    if not custom_user:
        return Response({'detail': 'User not found'}, status=404)
    
    # Users can only delete their own profile
    if custom_user.id != user_id:
        return Response({'detail': 'You can only delete your own profile'}, status=403)
    
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({'detail': 'User not found'}, status=404)
    
    # Delete OAuth tokens and Django user
    AccessToken.objects.filter(user=request.user).delete()
    RefreshToken.objects.filter(user=request.user).delete()
    request.user.delete()
    
    # Delete custom user
    user.delete()
    
    return Response(status=204)


@api_view(['POST'])
@permission_classes([AllowAny])
def refresh_token(request):
    """Refresh access token"""
    refresh_token_string = request.data.get('refresh_token')
    
    if not refresh_token_string:
        return Response({'detail': 'Refresh token required'}, status=400)
    
    try:
        refresh_token = RefreshToken.objects.get(token=refresh_token_string)
        
        # Get custom user
        custom_user = User.objects.get(username=refresh_token.user.username)
        
        # Revoke old tokens
        refresh_token.access_token.delete()
        refresh_token.delete()
        
        # Create new tokens
        token_data = create_oauth_token(custom_user.username, custom_user.id)
        
        return Response(token_data, status=200)
        
    except (RefreshToken.DoesNotExist, User.DoesNotExist):
        return Response({'detail': 'Invalid refresh token'}, status=401)