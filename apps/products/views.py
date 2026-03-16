from django.shortcuts import render, get_object_or_404, redirect

from django.http import JsonResponse
from django.template.loader import render_to_string

from .models import Product, ProductColor, ReviewRating, Wishlist
from apps.category.models import Category
from apps.orders.models import OrderProduct
from .forms import ReviewForm
from django.contrib import messages
from django.db.models import Q, Count, Sum
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from apps.marketing.models import Banner

def get_category_descendants(category_id, all_categories, visited=None):
    if visited is None:
        visited = set()
    
    if category_id in visited:
        return []
    visited.add(category_id)
    
    descendants = [category_id]
    # Find children in memory
    children = [c for c in all_categories if c.parent_id == category_id]
    
    for child in children:
        descendants.extend(get_category_descendants(child.id, all_categories, visited))
    return descendants

def product_list(request, category_slug=None):
    category_obj = None
    allowed_filter_slugs = ['shirts','t-shirts','sweatshirts','jeans','trousers','cargo-pants','suits','blazers']

    if category_slug:
        all_categories = list(Category.objects.all())
        category_obj = next((c for c in all_categories if c.slug == category_slug), None)
        if not category_obj:
            from django.http import Http404
            raise Http404("Category not found")
        all_category_ids = get_category_descendants(category_obj.id, all_categories)
        products = Product.objects.filter(category__id__in=all_category_ids, is_available=True).select_related('category').order_by('id')
    else:
        products = Product.objects.filter(is_available=True).select_related('category').order_by('id')

    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    try:
        paged_products = paginator.get_page(page)
    except PageNotAnInteger:
        paged_products = paginator.get_page(1)
    except EmptyPage:
        paged_products = paginator.get_page(paginator.num_pages)

    product_count = products.count()
    # Always provide curated home categories for filter UI (ensures visibility even if DB empty)
    name_map = {
        'shirts': 'Shirts',
        't-shirts': 'T-Shirts',
        'sweatshirts': 'Sweatshirts',
        'jeans': 'Jeans',
        'trousers': 'Trousers',
        'cargo-pants': 'Cargo Pants',
        'suits': 'Suits',
        'blazers': 'Blazers',
    }
    filter_categories = [{'slug': s, 'category_name': name_map.get(s, s.title())} for s in allowed_filter_slugs]

    context = {
        'products': paged_products,
        'product_count': product_count,
        'category_obj': category_obj,
        'category_name': category_obj.category_name if category_obj else None,
        'filter_categories': filter_categories,
    }

    template_name = 'products/category_products.html' if category_slug else 'products/product_list.html'
    return render(request, template_name, context)



# Categories where size selector must be hidden (Watches, Belts, Wallets)
SIZE_HIDE_CATEGORY_SLUGS = ('watches', 'belts', 'wallets')


def product_detail(request, category_slug, product_slug):
    try:
        single_product = Product.objects.select_related('category', 'category__parent').get(
            category__slug=category_slug, slug=product_slug
        )
        
        # Original simple reviews logic
        reviews = ReviewRating.objects.filter(product=single_product, status=True).order_by('-created_at')

        related_products = Product.objects.filter(
            category=single_product.category,
            is_available=True
        ).exclude(id=single_product.id)[:4]

    except Exception as e:
        raise e

    # Logic moved from template
    cat_slug = single_product.category.slug.lower() if single_product.category else ""
    
    # Hide size for specific categories
    is_no_size_category = cat_slug in SIZE_HIDE_CATEGORY_SLUGS
    show_size_selector = single_product.is_size_required and not is_no_size_category
    
    # Determine size type (Shoes vs Clothing)
    shoe_categories = ['sneakers', 'formal-shoes', 'shoes']
    is_shoe_category = cat_slug in shoe_categories
    
    # Stock status logic
    stock_state = 'out'
    if single_product.stock > 10:
        stock_state = 'in'
    elif single_product.stock > 0:
        stock_state = 'low'
    
    # Color variants
    color_variants = ProductColor.objects.filter(product=single_product, is_active=True).order_by('sort_order', 'id')
    
    orderproduct = None
    if request.user.is_authenticated:
        orderproduct = OrderProduct.objects.filter(user=request.user, product_id=single_product.id).exists()
    
    context = {
        'single_product': single_product,
        'reviews': reviews,
        'orderproduct': orderproduct,
        'related_products': related_products,
        'show_size_selector': show_size_selector,
        'is_shoe_category': is_shoe_category,
        'cat_slug': cat_slug, 
        'stock_state': stock_state,
        'color_variants': color_variants,
    }
    return render(request, 'products/product_detail.html', context)


def new_arrivals(request):

    # Try to fetch products from the last 30 days
    cutoff_date = timezone.now() - timedelta(days=30)
    products = Product.objects.filter(created_at__gte=cutoff_date, is_available=True).order_by('-created_at')
    
    # If no products found, fallback to the latest 12 products
    if not products.exists():
        products = Product.objects.filter(is_available=True).order_by('-created_at')[:12]


    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    paged_products = paginator.get_page(page)

    allowed_filter_slugs = ['shirts','t-shirts','sweatshirts','jeans','trousers','cargo-pants','suits','blazers']
    name_map = {'shirts':'Shirts','t-shirts':'T-Shirts','sweatshirts':'Sweatshirts','jeans':'Jeans','trousers':'Trousers','cargo-pants':'Cargo Pants','suits':'Suits','blazers':'Blazers'}
    context = {
        'products': paged_products,
        'category_name': 'New Arrivals',
        'filter_categories': [{'slug': s, 'category_name': name_map[s]} for s in allowed_filter_slugs],
    }
    return render(request, 'products/product_list.html', context)
def search(request):
    products = Product.objects.filter(is_available=True).order_by('-created_at')
    product_count = products.count()
    keyword = ""
    allowed_filter_slugs = ['shirts','t-shirts','sweatshirts','jeans','trousers','cargo-pants','suits','blazers']

    if 'keyword' in request.GET:
        keyword = request.GET.get('keyword')
        if keyword is not None:
            keyword = keyword.strip()
        if keyword:
            products = Product.objects.filter(
                Q(description__icontains=keyword) | Q(name__icontains=keyword),
                is_available=True
            ).order_by('-created_at')
            product_count = products.count()

    # Add pagination
    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    paged_products = paginator.get_page(page)

    context = {
        'products': paged_products,
        'product_count': product_count,
        'keyword': keyword,
        'filter_categories': [{'slug': s, 'category_name': {'shirts':'Shirts','t-shirts':'T-Shirts','sweatshirts':'Sweatshirts','jeans':'Jeans','trousers':'Trousers','cargo-pants':'Cargo Pants','suits':'Suits','blazers':'Blazers'}[s]} for s in allowed_filter_slugs],
    }
    return render(request, 'products/product_list.html', context)


def old_search_suggestions_ignore(request):
    from django.http import JsonResponse
    keyword = request.GET.get('keyword', '')
    data = []
    qs = Product.objects.filter(is_available=True)
    if keyword:
        qs = qs.filter(Q(description__icontains=keyword) | Q(name__icontains=keyword))
    qs = qs.order_by('name')
    for product in qs:
        variant_img = None
        try:
            first_variant = product.colors.filter(is_active=True, stock__gt=0).order_by('sort_order', 'id').first()
            if first_variant and first_variant.image:
                variant_img = first_variant.image.url
        except Exception:
            variant_img = None
        data.append({
            'name': product.name,
            'price': product.price,
            'mrp': product.mrp if product.mrp else None,
            'discount': product.get_discount_percentage(),
            'image': variant_img or (product.image.url if product.image else ''),
            'url': product.get_url()
        })
    return JsonResponse({'results': data})





def submit_review(request, product_id):
    url = request.META.get('HTTP_REFERER')
    if request.method == 'POST':
        try:
            reviews = ReviewRating.objects.get(user__id=request.user.id, product__id=product_id)
            form = ReviewForm(request.POST, instance=reviews)
            if form.is_valid():
                updated_review = form.save(commit=False)
                updated_review.status = True
                updated_review.save()
                messages.success(request, 'Thank you! Your review has been updated.')
                return redirect(url)
        except ReviewRating.DoesNotExist:
            form = ReviewForm(request.POST)
            if form.is_valid():
                data = ReviewRating()
                data.subject = form.cleaned_data['subject']
                data.rating = form.cleaned_data['rating']
                data.review = form.cleaned_data['review']
                data.ip = request.META.get('REMOTE_ADDR')
                data.product_id = product_id
                data.user_id = request.user.id
                data.status = True
                data.save()
                messages.success(request, 'Thank you! Your review has been submitted.')
                return redirect(url)
    return redirect(url)




def mens_ware(request):
    products = Product.objects.filter(
        Q(name__icontains='Men') | Q(description__icontains='Men'),
        is_available=True
    ).order_by('-created_at')

    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    paged_products = paginator.get_page(page)

    allowed_filter_slugs = ['shirts','t-shirts','sweatshirts','jeans','trousers','cargo-pants','suits','blazers']
    name_map = {'shirts':'Shirts','t-shirts':'T-Shirts','sweatshirts':'Sweatshirts','jeans':'Jeans','trousers':'Trousers','cargo-pants':'Cargo Pants','suits':'Suits','blazers':'Blazers'}
    context = {
        'products': paged_products,
        'category_name': "Men's Collection",
        'filter_categories': [{'slug': s, 'category_name': name_map[s]} for s in allowed_filter_slugs],
    }
    return render(request, 'products/product_list.html', context)




@login_required(login_url='login')
def wishlist(request):
    wishlist_items = Wishlist.objects.filter(user=request.user).order_by('-created_at')


    from apps.accounts.models import UserProfile
    try:
        userprofile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        userprofile = None

    context = {
        'wishlist_items': wishlist_items,
        'userprofile': userprofile,
    }
    return render(request, 'products/wishlist.html', context)

@login_required(login_url='login')
def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if not Wishlist.objects.filter(user=request.user, product=product).exists():
        Wishlist.objects.create(user=request.user, product=product)
        messages.success(request, f'{product.name} added to your wishlist.')
    else:
        messages.info(request, f'{product.name} is already in your wishlist.')
    return redirect('wishlist')

@login_required(login_url='login')
def remove_from_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    Wishlist.objects.filter(user=request.user, product=product).delete()
    messages.success(request, f'{product.name} removed from your wishlist.')
    return redirect('wishlist')





def best_sellers(request):

    products_with_sales = Product.objects.filter(
        is_available=True,
        orderproduct__ordered=True
    ).annotate(
        total_sold=Sum('orderproduct__quantity')
    ).filter(total_sold__gt=0).order_by('-total_sold', '-created_at')


    if not products_with_sales.exists():
        products = Product.objects.filter(is_available=True).order_by('-created_at')[:12]
    else:
        products = products_with_sales

    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    paged_products = paginator.get_page(page)

    allowed_filter_slugs = ['shirts','t-shirts','sweatshirts','jeans','trousers','cargo-pants','suits','blazers']
    name_map = {'shirts':'Shirts','t-shirts':'T-Shirts','sweatshirts':'Sweatshirts','jeans':'Jeans','trousers':'Trousers','cargo-pants':'Cargo Pants','suits':'Suits','blazers':'Blazers'}
    context = {
        'products': paged_products,
        'category_name': 'Best Sellers',
        'filter_categories': [{'slug': s, 'category_name': name_map[s]} for s in allowed_filter_slugs],
    }
    return render(request, 'products/product_list.html', context)


def blog(request): return render(request, 'blog.html')
def about_us(request): return render(request, 'about.html')
def contact(request): return render(request, 'contact.html')
def faq(request): return render(request, 'faq.html')




def search_suggestions(request):
    keyword = request.GET.get('keyword', '')
    data = []
    qs = Product.objects.filter(is_available=True)
    if keyword:
        qs = qs.filter(Q(description__icontains=keyword) | Q(name__icontains=keyword))
    qs = qs.order_by('name')
    for product in qs:
        data.append({
            'name': product.name,
            'price': product.price,
            'image': product.image.url if product.image else '',
            'url': product.get_url()
        })
    return JsonResponse({'results': data})


def filter_products(request):
    from django.core.paginator import Paginator
    
    categories = request.GET.getlist('category[]')
    sizes = request.GET.getlist('size[]')
    colors = request.GET.getlist('color[]')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    sort_by = request.GET.get('sort', 'newest')
    page = request.GET.get('page', 1)
    category_slug = request.GET.get('category_slug')
    
    products = Product.objects.filter(is_available=True).select_related('category').distinct()
    
    if category_slug:
        all_categories = list(Category.objects.all())
        category_obj = next((c for c in all_categories if c.slug == category_slug), None)
        if category_obj:
            all_category_ids = get_category_descendants(category_obj.id, all_categories)
            products = products.filter(category__id__in=all_category_ids)
    
    if categories:
        # Include descendants of selected categories
        all_categories = list(Category.objects.all())
        selected = [c for c in all_categories if c.slug in categories]
        id_set = set()
        for c in selected:
            for cid in get_category_descendants(c.id, all_categories):
                id_set.add(cid)
        if id_set:
            products = products.filter(category__id__in=list(id_set))
    
    # brand filtering removed
    
    if sizes:
        products = products.filter(sizes__name__in=sizes, sizes__is_active=True).distinct()
    
    if min_price:
        try:
            products = products.filter(price__gte=float(min_price))
        except ValueError:
            pass
    
    if max_price:
        try:
            products = products.filter(price__lte=float(max_price))
        except ValueError:
            pass
    
    if colors:
        color_products = Product.objects.filter(
            is_available=True,
            colors__name__in=colors,
            colors__is_active=True
        ).distinct()
        products = products.intersection(color_products)
    
    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    elif sort_by == 'popular':
        products = products.annotate(
            total_sold=Count('orderproduct')
        ).order_by('-total_sold', '-created_at')
    else:
        products = products.order_by('-created_at')
    
    paginator = Paginator(products, 12)
    try:
        paged_products = paginator.get_page(page)
    except PageNotAnInteger:
        paged_products = paginator.get_page(1)
    except EmptyPage:
        paged_products = paginator.get_page(paginator.num_pages)
    
    product_data = []
    for product in paged_products:
        # determine primary image with fallback to first related image, then main image field
        try:
            first_related = product.images.first()
            image_url = first_related.image.url if first_related and first_related.image else (product.image.url if product.image else None)
        except Exception:
            image_url = product.image.url if product.image else None
        product_data.append({
            'id': product.id,
            'name': product.name,
            'slug': product.slug,
            'category_slug': product.category.slug,
            'price': str(product.price),
            'mrp': str(product.mrp) if product.mrp else None,
            'discount': product.get_discount_percentage(),
            'image': image_url,
            'is_new': product.is_new(),
            'category': product.category.category_name,
            'url': product.get_url(),
        })
    
    pagination_html = ''
    if paged_products.has_other_pages():
        from django.template.loader import render_to_string
        from django import template
        t = template.Template('''
        {% if products.has_other_pages %}
        <nav aria-label="Page navigation" style="margin-top: 50px;">
            <ul class="pagination">
                {% if products.has_previous %}
                <li><a class="page-link" href="#" data-page="{{ products.previous_page_number }}">&laquo; Previous</a></li>
                {% endif %}
                {% for i in products.paginator.page_range %}
                {% if products.number == i %}
                <li><a class="page-link active" href="#">{{ i }}</a></li>
                {% else %}
                <li><a class="page-link" href="#" data-page="{{ i }}">{{ i }}</a></li>
                {% endif %}
                {% endfor %}
                {% if products.has_next %}
                <li><a class="page-link" href="#" data-page="{{ products.next_page_number }}">Next &raquo;</a></li>
                {% endif %}
            </ul>
        </nav>
        {% endif %}
        ''')
        from django.template import Context
        pagination_html = t.render(Context({'products': paged_products}))
    
    return JsonResponse({
        'products': product_data,
        'count': products.count(),
        'num_pages': paginator.num_pages,
        'current_page': int(page),
        'pagination_html': pagination_html,
    })


def get_filter_options(request):
    from django.db.models import Min, Max
    from apps.products.models import ProductSize
    
    categories = Category.objects.filter(parent__isnull=True).order_by('category_name')
    
    all_products = Product.objects.filter(is_available=True)
    price_range = all_products.aggregate(Min('price'), Max('price'))
    
    # brand list removed
    
    colors = ProductColor.objects.filter(
        product__is_available=True,
        is_active=True
    ).values_list('name', flat=True).distinct()
    
    sizes = ProductSize.objects.filter(
        product__is_available=True,
        is_active=True
    ).values_list('name', flat=True).distinct()
    
    context = {
        'categories': [{'slug': c.slug, 'name': c.category_name} for c in categories],
        'price_min': float(price_range['price__min'] or 0),
        'price_max': float(price_range['price__max'] or 10000),
        # 'brands' removed
        'colors': list(colors),
        'sizes': list(sizes),
    }
    return JsonResponse(context)


import re
from django.urls import reverse

FAQ_ANSWERS = {
    'shipping': '''<p><strong>Shipping & Delivery:</strong></p>
<ul>
<li>Standard delivery: 5-7 business days — delivered right to your door!</li>
<li>Express delivery: 2-3 business days — for when you need it ASAP</li>
<li>Free shipping on orders above ₹2000</li>
<li>International shipping available worldwide</li>
</ul>
<p style="margin-top:8px;">💡 Pro tip: Order before 2 PM for same-day dispatch on eligible items!</p>''',
    'return': '''<p><strong>Returns & Refunds:</strong></p>
<ul>
<li>30-day return policy for unworn items with tags attached</li>
<li>Easy online returns — just a few clicks!</li>
<li>Free returns for defective items</li>
<li>Refunds processed within 5-7 business days</li>
</ul>
<p style="margin-top:8px;">Not loving it? No worries — we make returns hassle-free!</p>''',
    'exchange': '''<p><strong>Size Exchanges:</strong></p>
<ul>
<li>Free size exchanges within 30 days</li>
<li>Simply request an exchange through your account</li>
<li>Subject to availability — we'll get you sorted quickly!</li>
</ul>
<p style="margin-top:8px;">Want to double-check your size first? I can help you find our size guide!</p>''',
    'order status': '''<p>I'd love to help you track your order! 📦</p>
<p>For the most up-to-date tracking info, please check your <a href="/accounts/orders/" style="color:#1A1A1A;font-weight:600;">account dashboard</a> or contact our support team — they'll have real-time updates for you!</p>
<p style="margin-top:8px;">Prices and availability are updated in real time on our website.</p>''',
    'track': '''<p>Track your order easily using the tracking number sent to your email! 📧</p>
<p>Visit our <a href="/orders/track_order/" style="color:#1A1A1A;font-weight:600;">Order Tracking</a> page for live delivery updates.</p>
<p style="margin-top:8px;">Having trouble? Our support team is here to help!</p>''',
    'payment': '''<p><strong>Accepted Payment Methods:</strong></p>
<ul>
<li>Credit/Debit Cards (Visa, MasterCard, Amex, RuPay)</li>
<li>UPI & Wallets (Paytm, PhonePe, Google Pay)</li>
<li>Net Banking</li>
<li>Cash on Delivery (COD)</li>
</ul>
<p style="margin-top:8px;">💳 Secure checkout — your payment info is always safe with us!</p>''',
    'size guide': '''<p>Finding your perfect fit is what we're all about! 🎯</p>
<p>Each product page has a detailed size guide with measurements. Just click on "Size Guide" below the size selector.</p>
<p>Need help? Tell me your measurements and I can recommend your ideal size — or browse by size!</p>
<p style="margin-top:8px;">Remember: Fit preferences vary! Some love slim, others prefer relaxed — choose what makes you feel confident!</p>''',
    'discount': '''<p>We love a good deal too! 🎉</p>
<ul>
<li>Sign up for our newsletter to get exclusive offers</li>
<li>Follow us on social media for flash sales</li>
<li>Check our homepage for seasonal promotions</li>
</ul>
<p style="margin-top:8px;">💰 Offers are updated regularly, so check our website for the latest deals!</p>''',
    'promotion': '''<p>Let's find you some amazing deals! 🛍️</p>
<ul>
<li>Seasonal sales — up to 50% off!</li>
<li>New customer discounts</li>
<li>Newsletter exclusive offers</li>
</ul>
<p style="margin-top:8px;">⚡ Offers are updated regularly, so check our website for the latest deals!</p>''',
    'sale': '''<p>You're in luck — there's always something on sale at Brioni! 🔥</p>
<p>Browse our <a href="/store/?on_sale=true" style="color:#1A1A1A;font-weight:600;">Sale section</a> for discounted items across all categories.</p>
<p style="margin-top:8px;">This item is currently available, but stock is limited — I'd recommend adding it to your cart soon!</p>''',
    'new arrival': '''<p>Ooh, you're after the latest styles! ✨</p>
<p>We just launched our Fresh Arrivals — want me to show you what's trending? I can display our newest pieces right here!</p>
<p>From statement pieces to everyday essentials, our latest collection has something for every occasion.</p>''',
    'trending': '''<p>Staying ahead of the curve — we love that for you! 🚀</p>
<p>Check out our trending styles and seasonal must-haves. Want me to show you our most popular pieces right now?</p>''',
    'coupon': '''<p>🎟️ Looking for coupon codes? You've come to the right place!</p>
<ul>
<li><strong>First Order:</strong> Get 10% off on your first order with code <strong>FIRST10</strong></li>
<li><strong>Newsletter Signup:</strong> Subscribe for exclusive deals & <strong>FLAT15</strong> off</li>
<li><strong>Seasonal Sales:</strong> Up to 50% off during big sales events</li>
<li><strong>Member Exclusives:</strong> Login for special member-only codes</li>
</ul>
<p style="margin-top:8px;">💡 <strong>Pro tip:</strong> You can only use ONE coupon code per order! Stackable offers don't combine.</p>
<p>Check our <a href="/store/?on_sale=true" style="color:#1A1A1A;font-weight:600;">Sale page</a> for more deals!</p>
<p style="margin-top:8px;">⚡ Offers are updated regularly, so check our website for the latest coupon codes!</p>''',
    'promo code': '''<p>🎟️ Looking for promo codes? You've come to the right place!</p>
<ul>
<li><strong>First Order:</strong> Get 10% off on your first order with code <strong>FIRST10</strong></li>
<li><strong>Newsletter Signup:</strong> Subscribe for exclusive deals & <strong>FLAT15</strong> off</li>
<li><strong>Seasonal Sales:</strong> Up to 50% off during big sales events</li>
<li><strong>Member Exclusives:</strong> Login for special member-only codes</li>
</ul>
<p style="margin-top:8px;">💡 <strong>Pro tip:</strong> You can only use ONE promo code per order!</p>
<p style="margin-top:8px;">⚡ Offers are updated regularly, so check our website for the latest promo codes!</p>''',
    'contact': '''<p>We're here for you! 💬</p>
<ul>
<li>Email: support@brioni.com</li>
<li>Phone: 1-800-BRIONI</li>
<li>Live Chat: Available 24/7</li>
</ul>
<p style="margin-top:8px;">Expect a response within 24 hours — we're always happy to help!</p>''',
    'help': '''<p>Welcome to Brioni — your personal style companion! 👗👔</p>
<p>Here's what I can help you with:</p>
<ul>
<li><strong>Find products:</strong> "Show me blue shirts" or "I need formal wear"</li>
<li><strong>Browse by category:</strong> "Suits", "Casual wear", "Accessories"</li>
<li><strong>Filter options:</strong> Price, size, color — just ask!</li>
<li><strong>New arrivals:</strong> "What's new?" or "Show me trending items"</li>
<li><strong>Size help:</strong> "What's my size?" — I'll point you to our guide</li>
<li><strong>Orders:</strong> Shipping, returns, tracking</li>
</ul>
<p style="margin-top:8px;">Or just tell me what you're looking for — let's find your perfect outfit! ✨</p>''',
}

CATEGORY_KEYWORDS = {
    'shirt': 'shirts',
    't-shirt': 't-shirts',
    'tshirt': 't-shirts',
    'polo': 'polo-t-shirts',
    'jeans': 'jeans',
    'trousers': 'trousers',
    'pants': 'trousers',
    'chinos': 'chinos',
    'cargo': 'cargo-pants',
    'shorts': 'shorts',
    'jacket': 'jackets',
    'blazer': 'blazers',
    'suit': 'suits',
    'formal': 'formal-shoes',
    'coat': 'coats',
    'sweater': 'sweaters',
    'hoodie': 'hoodies',
    'sweatshirt': 'sweatshirts',
    'cardigan': 'cardigans',
    'vest': 'vests',
    'sneaker': 'sneakers',
    'shoes': 'shoes',
    'formal shoe': 'formal-shoes',
    'casual shoe': 'casual-shoes',
    'loafer': 'loafers',
    'sandal': 'sandals',
    'slipper': 'slippers',
    'tie': 'ties',
    'socks': 'socks',
    'cap': 'caps',
    'watch': 'watches',
    'kurta': 'kurta',
    'sherwani': 'sherwani',
    'ethnic': 'ethnic-wear',
    'nightwear': 'nightwear',
    'pyjama': 'pyjamas',
    'boxer': 'boxers',
    'brief': 'briefs',
}

COLOR_KEYWORDS = {
    'black': 'Black',
    'white': 'White',
    'blue': 'Blue',
    'navy': 'Navy',
    'red': 'Red',
    'green': 'Green',
    'grey': 'Grey',
    'gray': 'Grey',
    'brown': 'Brown',
    'beige': 'Beige',
    'pink': 'Pink',
    'purple': 'Purple',
    'orange': 'Orange',
    'yellow': 'Yellow',
}

SIZE_KEYWORDS = ['xs', 's', 'small', 'm', 'medium', 'l', 'large', 'xl', 'xxl', 'extra large']


from django.views.decorators.csrf import csrf_exempt

LOGIN_REQUIRED_KEYWORDS = ['show', 'find', 'search', 'looking for', 'want to buy', 'need', 'browse', 'view', 'products', 'items', 'jeans', 'shirt', 'jacket', 'shoes', 'sneakers', 'blazer', 'sweater', 'hoodie', 'trousers', 'pants', 'under', 'price', 'size', 'color', 'recommend', 'new arrival', 'trending', 'sale', 'promotion']

BASIC_QUESTIONS = ['shipping', 'return', 'exchange', 'payment', 'track', 'order status', 'discount', 'contact', 'size guide', 'help', 'delivery', 'refund', 'promotion', 'sale', 'new arrival', 'trending', 'on sale', 'latest', 'new collection', 'what size', 'coupon', 'promo code', 'voucher', 'coupon code', 'discount code']

THANK_YOU_ACK = ['thanks', 'thank you', 'thx', 'ty', 'ok', 'okay', 'alright', 'got it', 'great', 'perfect', 'nice', 'cool', 'bye', 'goodbye', 'see you', 'no problem', 'sure', 'yes', 'yeah', 'yep', 'no', 'not now', 'maybe later', 'ha', 'han', 'hy']

def get_product_data(products):
    """Safely extract product data with error handling"""
    product_data = []
    for p in products:
        try:
            product_data.append({
                'id': p.id,
                'name': p.name,
                'slug': p.slug,
                'category_slug': p.category.slug if p.category else '',
                'price': str(p.price),
                'mrp': str(p.mrp) if p.mrp else None,
                'discount': p.get_discount_percentage(),
                'image': p.image.url if p.image else None,
                'url': p.get_url() if p.slug and p.category else f'/store/category/{p.category.slug}/{p.slug}/' if p.category else '#',
            })
        except Exception:
            continue
    return product_data

@csrf_exempt
def chatbot(request):
    try:
        if request.method != 'POST':
            return JsonResponse({'error': 'POST method required', 'response': 'Something went wrong. Please try again.'}, status=405)
        
        import json
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '').strip().lower()
        except:
            return JsonResponse({'response': 'Invalid request. Please try again.'}, status=400)
        
        if not user_message:
            return JsonResponse({'response': 'Please type a message to get started.'})
        
        try:
            is_authenticated = hasattr(request, 'user') and request.user.is_authenticated
        except:
            is_authenticated = False
        
        original_message = data.get('message', '').strip()
        user_lower = user_message
        
        if any(greeting in user_lower for greeting in ['hello', 'hi', 'hey', 'hy', 'hii', 'hiii', 'good morning', 'good evening', 'good afternoon', 'greetings', 'whats up', 'wassup', 'good day', 'howdy']):
            if is_authenticated:
                username = request.user.first_name or request.user.username
                return JsonResponse({
                    'response': f"""<p>Hey {username}! 👋 Welcome back to Brioni!</p>
<p>Ready to find your next favorite piece? Here's what I can help with:</p>
<ul>
<li>✨ <strong>New Arrivals:</strong> "What's new?" or "Show me the latest collection"</li>
<li>👔 <strong>Style Help:</strong> "I need formal wear" or "Show me casual shirts"</li>
<li>💰 <strong>Deals:</strong> "Any sales?" or "Show me discounts"</li>
<li>📦 <strong>Orders:</strong> Shipping, returns, tracking</li>
</ul>
<p style="margin-top:8px;">Just tell me what you're looking for — let's find your perfect look! ✨</p>""",
                    'is_authenticated': True,
                    'products': []
                })
            else:
                return JsonResponse({
                    'response': """<p>Hey there! 👋 Welcome to Brioni — your personal style companion!</p>
<p>Here's what I can help you with:</p>
<ul>
<li>✨ <strong>New Arrivals:</strong> "What's new?" or "Show me trending items"</li>
<li>👔 <strong>Shopping:</strong> "Show me shirts" or "I need formal wear"</li>
<li>💰 <strong>Deals & Sales:</strong> "Any promotions?" or "What's on sale?"</li>
<li>📦 <strong>Orders:</strong> Shipping, returns, tracking info</li>
</ul>
<p style="margin-top:8px;"><a href="/accounts/login/" style="color:#1A1A1A;font-weight:600;">Login</a> for personalized recommendations based on your style preferences!</p>
<p style="margin-top:4px;font-size:12px;color:#666;">Prices and availability are updated in real time on our website.</p>""",
                    'needs_login': True,
                    'products': []
                })
        
        needs_login = any(kw in user_lower for kw in LOGIN_REQUIRED_KEYWORDS)
        is_basic_question = any(q in user_lower for q in BASIC_QUESTIONS)
        
        if not is_authenticated and needs_login and not is_basic_question:
            login_msg = f"""<p>Hey there! 👋 Welcome to Brioni!</p>
<p>To get personalized product recommendations and full assistance, please <a href="/accounts/login/" style="color: #1A1A1A; font-weight: 600; text-decoration: underline;">login</a>.</p>
<p>No worries — you can still ask me questions about:</p>
<ul>
<li>📦 Shipping and delivery</li>
<li>🔄 Returns and exchanges</li>
<li>💳 Payment methods</li>
<li>🚚 Order tracking</li>
<li>💰 Current deals and promotions</li>
</ul>
<p style="margin-top:8px;">Prices and availability are updated in real time on our website.</p>"""
            return JsonResponse({
                'response': login_msg,
                'needs_login': True,
                'products': []
            })
        
        for faq_key, faq_answer in FAQ_ANSWERS.items():
            if faq_key in user_lower:
                if not is_authenticated:
                    faq_answer += '<p style="margin-top: 10px;"><a href="/accounts/login/" style="color: #1A1A1A; font-weight: 600;">Login</a> for more personalized help!</p>'
                return JsonResponse({'response': faq_answer, 'products': []})
        
        if any(ack in user_lower for ack in THANK_YOU_ACK):
            thank_responses = [
                "<p>You're welcome! 😊 Happy to help! Let me know if you need anything else!</p>",
                "<p>Anytime! 🙌 Feel free to ask if you need more style help!</p>",
                "<p>Glad I could help! ✨ Come back anytime for more fashion tips!</p>",
                "<p>My pleasure! 🛍️ Need anything else? I'm here!</p>",
                "<p>You're welcome! Take care and keep shopping stylish! 👗👔</p>",
                "<p>No problem! 😊 Let me know if you need help with anything else!</p>",
                "<p>Take care! ✨ See you next time at Brioni!</p>",
                "<p>Alright! 🙌 Any time you need style advice, just ask!</p>",
            ]
            import random
            return JsonResponse({
                'response': random.choice(thank_responses),
                'is_authenticated': is_authenticated,
                'products': []
            })
        
        price_match = re.search(r'under\s*\$?(\d+)|between\s*\$?(\d+)\s*(?:and|-)?\s*\$?(\d+)|(\d+)\s*(?:dollars?)?\s*(?:and|-)?\s*(\d+)\s*(?:dollars?)?', user_lower)
        size_match = re.search(r'\b(x?s?|m|l|xl|xxl|small|medium|large|extra\s*large)\b', user_lower)
        color_match = None
        for color_key, color_val in COLOR_KEYWORDS.items():
            if color_key in user_lower:
                color_match = color_val
                break
        
        category_match = None
        for keyword, category in CATEGORY_KEYWORDS.items():
            if keyword in user_lower:
                category_match = category
                break
        
        filters = {}
        redirect_url = '/store/?'
        has_filters = False
        
        if category_match:
            filters['category'] = [category_match]
            redirect_url += f'category={category_match}&'
            has_filters = True
        
        if color_match:
            filters['color'] = [color_match]
            redirect_url += f'color={color_match.lower()}&'
            has_filters = True
        
        if size_match:
            size = size_match.group(1).upper()
            if size == 'SMALL': size = 'S'
            elif size == 'MEDIUM': size = 'M'
            elif size == 'LARGE': size = 'L'
            elif size == 'EXTRA LARGE': size = 'XL'
            filters['size'] = [size]
            redirect_url += f'size={size}&'
            has_filters = True
        
        if price_match:
            if price_match.group(1):
                filters['max_price'] = price_match.group(1)
                redirect_url += f"max_price={price_match.group(1)}&"
                has_filters = True
            elif price_match.group(2) and price_match.group(3):
                filters['min_price'] = price_match.group(2)
                filters['max_price'] = price_match.group(3)
                redirect_url += f"min_price={price_match.group(2)}&max_price={price_match.group(3)}&"
                has_filters = True
        
        if has_filters:
            products = Product.objects.filter(is_available=True).select_related('category')
        
        if category_match:
            products = products.filter(category__slug=category_match)
        
        if color_match:
            products = products.filter(colors__name__iexact=color_match, colors__is_active=True).distinct()
        
        if price_match:
            if price_match.group(1):
                products = products.filter(price__lte=float(price_match.group(1)))
            elif price_match.group(2) and price_match.group(3):
                products = products.filter(
                    price__gte=float(price_match.group(2)),
                    price__lte=float(price_match.group(3))
                )
        
        products = list(products[:8])
        
        if not products:
            products = list(Product.objects.filter(is_available=True).select_related('category')[:8])
        
        product_data = []
        for p in products:
            product_data.append({
                'id': p.id,
                'name': p.name,
                'slug': p.slug,
                'category_slug': p.category.slug,
                'price': str(p.price),
                'mrp': str(p.mrp) if p.mrp else None,
                'discount': p.get_discount_percentage(),
                'image': p.image.url if p.image else None,
                'url': p.get_url(),
            })
        
        filter_desc = []
        if category_match:
            filter_desc.append(category_match.replace('-', ' '))
        if color_match:
            filter_desc.append(color_match)
        if size_match:
            filter_desc.append(size_match.group(1))
        if price_match:
            if price_match.group(1):
                filter_desc.append(f"under ${price_match.group(1)}")
            elif price_match.group(2) and price_match.group(3):
                filter_desc.append(f"${price_match.group(2)}-${price_match.group(3)}")
        
        if product_data:
            if filter_desc:
                filter_str = ' '.join(filter_desc).strip()
                response_msg = f"<p>Here are some amazing {filter_str} pieces I found for you! ✨</p>"
            else:
                response_msg = "<p>Here are some curated picks I think you'll love! 👇</p>"
        else:
            response_msg = f"<p>Hmm, couldn't find an exact match — but let me show you what's trending instead! 🔥</p>"
            redirect_url = '/store/?'
        
        return JsonResponse({
            'response': response_msg,
            'products': product_data,
            'redirect_url': redirect_url.rstrip('&?'),
            'is_authenticated': is_authenticated
        })
        
        search_query = re.sub(r'\b(show|me|find|get|looking for|i want|i need|can you|please|try)\b', '', user_lower).strip()
        search_query = re.sub(r'\b(products?|items?|clothing|fashion|wear)\b', '', search_query).strip()
        
        if len(search_query) >= 2:
            products = Product.objects.filter(
                is_available=True,
                name__icontains=search_query
            ).select_related('category')[:8]
            
            if not products:
                products = Product.objects.filter(
                    is_available=True,
                    description__icontains=search_query
                ).select_related('category')[:8]
            
            if products:
                product_data = []
                for p in products:
                    product_data.append({
                        'id': p.id,
                        'name': p.name,
                        'slug': p.slug,
                        'category_slug': p.category.slug,
                        'price': str(p.price),
                        'mrp': str(p.mrp) if p.mrp else None,
                        'discount': p.get_discount_percentage(),
                        'image': p.image.url if p.image else None,
                        'url': p.get_url(),
                    })
            
            return JsonResponse({
                'response': f"<p>Here are some results for \"{original_message}\":</p>",
                'products': product_data,
                'redirect_url': f"/search/?keyword={search_query}",
                'is_authenticated': is_authenticated
            })
        
        if 'browse' in user_lower or 'all products' in user_lower or 'shop' in user_lower or 'show all' in user_lower:
            return JsonResponse({
                'response': '<p>Awesome! Let me show you our entire collection — ready to discover your next favorite piece? 👗👔</p>',
                'redirect_url': '/store/',
                'is_authenticated': is_authenticated
            })
        
        if 'new arrival' in user_lower or 'latest' in user_lower or 'new collection' in user_lower:
            return JsonResponse({
                'response': '<p>So exciting — you want to see the latest drops! ✨ We just launched our newest styles. Let me show you what\'s fresh!</p>',
                'redirect_url': '/store/?sort=newest',
                'is_authenticated': is_authenticated
            })
        
        if 'trending' in user_lower or 'popular' in user_lower or 'best seller' in user_lower:
            return JsonResponse({
                'response': '<p>Great taste! These are our most-loved pieces right now — customer favorites! 🔥 Let me show you what\'s trending!</p>',
                'redirect_url': '/store/?sort=popular',
                'is_authenticated': is_authenticated
            })
        
        if 'sale' in user_lower or 'discount' in user_lower or 'offer' in user_lower or 'deal' in user_lower:
            return JsonResponse({
                'response': '<p>You\'re in the right place! 🛍️ Check out our current deals and savings — great style, amazing prices!</p><p style="margin-top:8px;">This item is currently available, but stock is limited — I\'d recommend adding it to your cart soon!</p>',
                'redirect_url': '/store/?on_sale=true',
                'is_authenticated': is_authenticated
            })
        
        return JsonResponse({
            'response': '''<p>Oops! I didn't quite catch that — but I'm still here to help! 😊</p>
<p>Here are some things I can help you with:</p>
<ul>
<li>✨ <strong>New Arrivals:</strong> "What's new?" or "Show me the latest collection"</li>
<li>👔 <strong>Find Products:</strong> "show me blue shirts" or "I need formal wear"</li>
<li>💰 <strong>Deals:</strong> "Any sales?" or "Show me discounts"</li>
<li>📏 <strong>Size Help:</strong> "What's my size?" or check our size guide</li>
<li>📦 <strong>Orders:</strong> Shipping, returns, tracking info</li>
</ul>
<p style="margin-top:8px;">Or just browse our <a href="/store/" style="color:#1A1A1A;font-weight:600;">full collection</a> — happy shopping! 🛍️</p>''',
            'is_authenticated': is_authenticated,
            'products': []
        })
    except Exception as e:
        import logging
        logging.error(f"Chatbot error: {str(e)}")
        return JsonResponse({
            'response': 'Something went wrong. Please try again.'
        })
