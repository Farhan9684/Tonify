from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import User
import uuid
import os

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password')
    
    return render(request, 'users/login.html')

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        
        if password != password2:
            messages.error(request, 'Passwords do not match')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered')
        else:
            # Create the new user
            user = User.objects.create_user(
                username=username, 
                email=email, 
                password=password
            )         
            user.backend = 'django.contrib.auth.backends.ModelBackend'
            login(request, user)
            messages.success(request, 'Account created successfully! Welcome to Tonify!')
            return redirect('home')
    
    return render(request, 'users/signup.html')

@login_required
def profile_view(request):
    if request.method == 'POST':
        # Check if an image was uploaded
        if 'avatar' in request.FILES:
            avatar_file = request.FILES['avatar']
            
            # Get the file extension (e.g., .jpg, .png)
            ext = os.path.splitext(avatar_file.name)[1]
            if not ext:
                ext = '.jpg' # Default fallback
                
            # Create a new, short filename (e.g., avatar_1_a2b3c4.png)
            new_filename = f"avatar_{request.user.id}_{uuid.uuid4().hex[:8]}{ext}"
            
            # Assign the new name to the file object
            avatar_file.name = new_filename
            
            # Save to user
            request.user.avatar = avatar_file
            request.user.save()
            
            messages.success(request, "Profile photo updated successfully!")
            return redirect('profile')

    return render(request, 'users/profile.html', {'user': request.user})

def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')