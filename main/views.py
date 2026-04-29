from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.utils import timezone
from datetime import timedelta
import random
from .models import Category, Product, CartItem, Subscriber, Rating, Order, PasswordResetCode
from .forms import RatingForm, SubscriberForm, RegisterForm, LoginForm, ResetRequestForm, ResetCodeForm

def get_categories():
    return Category.objects.all()

def home(request):
    subscribe_success = False
    if request.method == 'POST' and 'subscribe' in request.POST:
        form = SubscriberForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                subscribe_success = True
            except:
                pass
        form = SubscriberForm()
    else:
        form = SubscriberForm()

    context = {
        'categories': get_categories(),
        'products': Product.objects.filter(in_stock=True)[:6],
        'subscribe_form': form,
        'subscribe_success': subscribe_success,
    }
    return render(request, 'main/index.html', context)

def catalog(request):
    context = {
        'categories': get_categories(),
        'products': Product.objects.all(),
    }
    return render(request, 'main/catalog.html', context)

def category_detail(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=category)
    context = {
        'categories': get_categories(),
        'category': category,
        'products': products,
    }
    return render(request, 'main/category_detail.html', context)

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    ratings = Rating.objects.filter(product=product).order_by('-created_at')
    rating_form = RatingForm()

    if request.method == 'POST' and 'rate' in request.POST:
        rating_form = RatingForm(request.POST)
        if rating_form.is_valid():
            r = rating_form.save(commit=False)
            r.product = product
            r.save()
            return redirect('product_detail', product_id=product_id)

    context = {
        'categories': get_categories(),
        'product': product,
        'ratings': ratings,
        'rating_form': rating_form,
        'avg_rating': product.average_rating(),
    }
    return render(request, 'main/product_detail.html', context)

def cart(request):
    if not request.session.session_key:
        request.session.create()
    session_key = request.session.session_key
    items = CartItem.objects.filter(session_key=session_key)
    total = sum(item.total_price() for item in items)
    context = {
        'categories': get_categories(),
        'items': items,
        'total': total,
    }
    return render(request, 'main/cart.html', context)

def add_to_cart(request, product_id):
    if not request.session.session_key:
        request.session.create()
    session_key = request.session.session_key
    product = get_object_or_404(Product, id=product_id)
    item, created = CartItem.objects.get_or_create(session_key=session_key, product=product)
    if not created:
        item.quantity += 1
        item.save()
    return redirect('cart')

def remove_from_cart(request, item_id):
    if not request.session.session_key:
        request.session.create()
    session_key = request.session.session_key
    item = get_object_or_404(CartItem, id=item_id, session_key=session_key)
    item.delete()
    return redirect('cart')

def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = RegisterForm()
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            login(request, user)
            return redirect('home')
    return render(request, 'main/register.html', {'form': form, 'categories': get_categories()})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = LoginForm()
    error = ''
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            if user:
                login(request, user)
                return redirect('home')
            else:
                error = 'Невірний логін або пароль'
    return render(request, 'main/login.html', {'form': form, 'error': error, 'categories': get_categories()})

def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def profile_view(request):
    if request.user.is_superuser:
        orders = Order.objects.all().order_by('-created_at')
    else:
        orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'main/profile.html', {
        'categories': get_categories(),
        'orders': orders,
    })

def reset_request_view(request):
    form = ResetRequestForm()
    success = False
    error = ''
    if request.method == 'POST':
        form = ResetRequestForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            try:
                user = User.objects.get(email=email)
                code = str(random.randint(100000, 999999))
                PasswordResetCode.objects.filter(user=user).delete()
                PasswordResetCode.objects.create(
                    user=user,
                    code=code,
                    expires_at=timezone.now() + timedelta(minutes=10)
                )
                send_mail(
                    'Відновлення паролю FreshMart',
                    f'Ваш код для відновлення паролю: {code}\nКод дійсний 10 хвилин.',
                    None,
                    [email],
                )
                request.session['reset_email'] = email
                return redirect('reset_confirm')
            except User.DoesNotExist:
                error = 'Користувача з таким email не знайдено'
    return render(request, 'main/reset_request.html', {
        'form': form, 'error': error, 'categories': get_categories()
    })

def reset_confirm_view(request):
    form = ResetCodeForm()
    error = ''
    email = request.session.get('reset_email', '')
    if request.method == 'POST':
        form = ResetCodeForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['code']
            try:
                user = User.objects.get(email=email)
                reset = PasswordResetCode.objects.filter(user=user, code=code).first()
                if reset and reset.is_valid():
                    user.set_password(form.cleaned_data['new_password'])
                    user.save()
                    reset.delete()
                    return redirect('login')
                else:
                    error = 'Невірний або прострочений код'
            except User.DoesNotExist:
                error = 'Помилка. Спробуйте знову.'
    return render(request, 'main/reset_confirm.html', {
        'form': form, 'error': error, 'categories': get_categories()
    })

def about(request):
    return render(request, 'main/about.html', {'categories': get_categories()})

def contacts(request):
    return render(request, 'main/contacts.html', {'categories': get_categories()})