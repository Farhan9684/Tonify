import os
import json
import uuid
from datetime import timedelta
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.utils import timezone
from .models import ImageJob, Payment

# Styles that cost 0 credits
FREE_STYLES = []

# Styles that require PyTorch (GPU)
PYTORCH_STYLES = ['3d', '2d', 'anime', 'ghibli', 'comic', 'pencil', 'painting']

# Import processing functions with error handling
try:
    from .processing import (
        process_3d, process_2d, process_anime, process_ghibli,
        process_comic, process_pencil, process_painting,
        TORCH_AVAILABLE
    )
    print(f"✅ Processing module loaded. TORCH_AVAILABLE: {TORCH_AVAILABLE}")
except ImportError as e:
    print(f"⚠️ Error importing processing module: {e}")
    TORCH_AVAILABLE = False
    # Define dummy functions in case import fails
    def process_3d(*args): raise NotImplementedError("PyTorch not installed")
    def process_2d(*args): raise NotImplementedError("PyTorch not installed")
    def process_anime(*args): raise NotImplementedError("PyTorch not installed")
    def process_ghibli(*args): raise NotImplementedError("PyTorch not installed")
    def process_comic(*args): raise NotImplementedError("PyTorch not installed")
    def process_pencil(*args): pass
    def process_painting(*args): pass


STYLE_PROCESSORS = {
    '3d': process_3d if TORCH_AVAILABLE else None,
    '2d': process_2d if TORCH_AVAILABLE else None,
    'anime': process_anime if TORCH_AVAILABLE else None,
    'ghibli': process_ghibli if TORCH_AVAILABLE else None, 
    'comic': process_comic if TORCH_AVAILABLE else None,
    'pencil': process_pencil,
    'painting': process_painting
}


def landing_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    return render(request, 'landing.html')


def check_monthly_reset(user):
    # Resets free credits to 5 if a month has passed since last reset.   
    if not hasattr(user, 'last_credit_reset') or not user.last_credit_reset:
        return

    now = timezone.now()
    if (now - user.last_credit_reset).days >= 30:
        # Give 5 free credits if below 5. 
        if user.credits < 5:
            user.credits = 5
            user.last_credit_reset = now
            user.save()

@login_required
def home_view(request):
    # Check for monthly credit reset
    check_monthly_reset(request.user)
    
    available_styles = []
    unavailable_styles = []
    
    for style, processor in STYLE_PROCESSORS.items():
        if processor is not None:
            available_styles.append(style)
        else:
            unavailable_styles.append(style)
    
    # Fetch recent jobs for the bottom gallery
    recent_jobs = ImageJob.objects.filter(user=request.user).order_by('-created_at')[:8]
    
    context = {
        'user': request.user,
        'credits': request.user.credits,
        'available_styles': available_styles,
        'unavailable_styles': unavailable_styles,
        'free_styles': FREE_STYLES,
        'pytorch_available': TORCH_AVAILABLE,
        'recent_jobs': recent_jobs
    }
    return render(request, 'images/home.html', context)

@login_required
@csrf_exempt
def process_image_view(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)
    
    user = request.user
    style = request.POST.get('style')
    uploaded_file = request.FILES.get('image')
    
    if not style or not uploaded_file:
        return JsonResponse({'error': 'Missing style or image'}, status=400)
    
    # Check if style is supported
    if style not in STYLE_PROCESSORS:
        return JsonResponse({'error': 'Invalid style'}, status=400)
    
    # CREDIT LOGIC START
    cost = 0 if style in FREE_STYLES else 1
    
    if cost > 0 and user.credits < cost:
         return JsonResponse({
            'error': 'Insufficient credits. This style costs 1 Credit. Please Top Up.',
            'upgrade_required': True
        }, status=403)
    # CREDIT LOGIC END 

    # Check if PyTorch is needed but not available
    if style in PYTORCH_STYLES and not TORCH_AVAILABLE:
        return JsonResponse({
            'error': f'{style.upper()} style requires PyTorch and GPU processing. Please use Pencil or Painting styles, or install PyTorch.',
            'pytorch_required': True
        }, status=503)
    
    try:
        # Save original image
        original_path = os.path.join(settings.MEDIA_ROOT, 'originals', uploaded_file.name)
        os.makedirs(os.path.dirname(original_path), exist_ok=True)
        
        with open(original_path, 'wb+') as f:
            for chunk in uploaded_file.chunks():
                f.write(chunk)
        
        # Process image
        output_filename = f"{style}_{user.id}_{uploaded_file.name}"
        output_path = os.path.join(settings.MEDIA_ROOT, 'processed', output_filename)
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        processor = STYLE_PROCESSORS[style]
        if processor is None:
            return JsonResponse({
                'error': f'{style} processor not available. PyTorch required.'
            }, status=503)
        
        print(f"🎨 Processing {style} style for user {user.username}...")
        processor(original_path, output_path)
        print(f"✅ Processing complete!")
        
        # DEDUCT CREDITS
        if cost > 0:
            user.credits -= cost
            user.save()

        # Save to database
        job = ImageJob.objects.create(
            user=user,
            style=style,
            original_image=f'originals/{uploaded_file.name}',
            processed_image=f'processed/{output_filename}'
        )
        
        return JsonResponse({
            'success': True,
            'original': job.original_image.url,
            'processed': job.processed_image.url,
            'remaining': user.credits 
        })
        
    except ImportError as e:
        return JsonResponse({
            'error': f'Missing dependencies: {str(e)}. Please install PyTorch and required packages.'
        }, status=503)
    except Exception as e:
        print(f"❌ Error processing image: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)

@login_required
def history_view(request):
    jobs = ImageJob.objects.filter(user=request.user).order_by('-created_at')[:50]
    
    # Pass credits to template for the header badge
    context = {
        'jobs': jobs,
        'credits': request.user.credits,
        'user': request.user
    }
    return render(request, 'images/history.html', context)

@login_required
def payment_view(request):
    """Renders the pricing plan page."""
    # Note: These values are for display only. Logic is in mock_payment_success
    PLANS = {
        'monthly': {'name': 'Monthly Spark', 'credits': 15, 'price': 10},
        'quarterly': {'name': 'Creative Quarter', 'credits': 50, 'price': 30}
    }
    return render(request, 'images/payment.html', {'plans': PLANS})

@login_required
def checkout_view(request):
    """Renders the secure dummy checkout page."""
    return render(request, 'images/checkout.html')

@login_required
@csrf_exempt
def mock_payment_success(request):
    """
    Handles the mock payment success from checkout.html.
    Updates user credits based on the plan selected.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)

    try:
        data = json.loads(request.body)
        plan_id = data.get('plan_id')
        method = data.get('method', 'card') 
        
        # PRICING LOGIC 
        PLANS = {
            'monthly': {'credits': 15, 'price': 10},   # 10rs = 15 credits
            'quarterly': {'credits': 50, 'price': 30}  # 30rs = 50 credits
        }
        
        if plan_id not in PLANS:
            return JsonResponse({'error': 'Invalid Plan'}, status=400)

        selected_plan = PLANS[plan_id]
        
        # 1. Add Credits
        request.user.credits += selected_plan['credits']
        request.user.save()
        
        # 2. Generate Fake Transaction IDs
        fake_order_id = f"ord_{uuid.uuid4().hex[:10]}"
        fake_payment_id = f"pay_{uuid.uuid4().hex[:10]}"
        
        # 3. Record Payment
        Payment.objects.create(
            user=request.user,
            amount=selected_plan['price'],
            subscription_type=plan_id,
            card_holder=f"Mock {method.upper()}",
            card_last4="XXXX",
            razorpay_order_id=fake_order_id,
            razorpay_payment_id=fake_payment_id,
            is_successful=True
        )
        
        return JsonResponse({
            'success': True,
            'message': f"Payment Successful! Added {selected_plan['credits']} credits.",
            'new_balance': request.user.credits
        })
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)