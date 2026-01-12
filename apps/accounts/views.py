from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from .models import User
from .serializers import UserCreateSerializer, UserLoginSerializer, UserResponseSerializer
from django.http import JsonResponse

def test_view(request):
    return JsonResponse({'status': 'ok'})

@api_view(['POST'])
@csrf_exempt
def register(request):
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
    
    return Response({'message': 'User created successfully', 'id': user.id}, status=201)


@api_view(['POST'])
def login(request):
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
    
    return Response({'message': 'Login successful'}, status=200)


@api_view(['GET'])
def get_user(request, user_id):
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({'detail': 'User not found'}, status=404)
    
    data = {'id': user.id, 'username': user.username}
    return Response(data, status=200)


@api_view(['PUT'])
def update_user(request, user_id):
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({'detail': 'User not found'}, status=404)
    
    username = request.data.get('username')
    password = request.data.get('password')
    
    if username:
        user.username = username
    if password:
        user.set_password(password)
    
    user.save()
    
    return Response({'message': 'User updated', 'id': user.id, 'username': user.username}, status=200)


@api_view(['DELETE'])
def delete_user(request, user_id):
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({'detail': 'User not found'}, status=404)
    
    user.delete()
    return Response(status=204)