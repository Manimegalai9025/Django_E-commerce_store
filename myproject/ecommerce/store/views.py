from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .models import Product, Order

def home(request):
    products = Product.objects.all()
    return render(request, 'store/home.html', {'products': products})

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'store/login.html')

def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']
        
        if password == confirm_password:
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Username already exists')
            else:
                user = User.objects.create_user(username=username, email=email, password=password)
                login(request, user)
                return redirect('home')
        else:
            messages.error(request, 'Passwords do not match')
    return render(request, 'store/register.html')

def logout_view(request):
    logout(request)
    return redirect('home')

def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = request.session.get('cart', {})
    
    if str(product_id) in cart:
        cart[str(product_id)]['quantity'] += 1
    else:
        cart[str(product_id)] = {
            'name': product.name,
            'price': str(product.price),
            'quantity': 1,
            'image': str(product.image) if product.image else ''
        }
    
    request.session['cart'] = cart
    messages.success(request, f'{product.name} added to cart!')
    return redirect('home')

def cart_view(request):
    cart = request.session.get('cart', {})
    total = 0
    items = []
    
    for product_id, item in cart.items():
        price = float(item['price'])
        quantity = item['quantity']
        subtotal = price * quantity
        total += subtotal
        items.append({
            'id': product_id,
            'name': item['name'],
            'price': price,
            'quantity': quantity,
            'subtotal': subtotal,
            'image': item['image']
        })
    
    return render(request, 'store/cart.html', {'items': items, 'total': total})

def update_cart(request, product_id):
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 0))
        cart = request.session.get('cart', {})
        
        if quantity > 0:
            cart[str(product_id)]['quantity'] = quantity
        else:
            if str(product_id) in cart:
                del cart[str(product_id)]
        
        request.session['cart'] = cart
    
    return redirect('cart')

def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    if str(product_id) in cart:
        del cart[str(product_id)]
        request.session['cart'] = cart
        messages.success(request, 'Item removed from cart')
    return redirect('cart')

@login_required
def checkout_view(request):
    cart = request.session.get('cart', {})
    if not cart:
        messages.error(request, 'Your cart is empty')
        return redirect('home')
    
    total = 0
    for item in cart.values():
        total += float(item['price']) * item['quantity']
    
    if request.method == 'POST':
        address = request.POST.get('address')
        phone = request.POST.get('phone')
        
        for product_id, item in cart.items():
            product = get_object_or_404(Product, id=product_id)
            Order.objects.create(
                user=request.user,
                product=product,
                quantity=item['quantity'],
                total_price=float(item['price']) * item['quantity'],
                address=address,
                phone=phone
            )
        
        request.session['cart'] = {}
        messages.success(request, 'Order placed successfully!')
        return redirect('order_success')
    
    return render(request, 'store/checkout.html', {'total': total, 'items': cart})

@login_required
def order_success(request):
    return render(request, 'store/order_success.html')

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-order_date')
    return render(request, 'store/order_history.html', {'orders': orders})