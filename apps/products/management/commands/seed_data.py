from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from apps.products.models import Category, Product


def create_placeholder_image(product):
    image_dir = Path(settings.MEDIA_ROOT) / 'products'
    image_dir.mkdir(exist_ok=True)

    filename = f"{slugify(product.name)}.png"
    image_path = image_dir / filename

    if image_path.exists():
        return f'products/{filename}'

    width, height = 900, 900
    image = Image.new('RGB', (width, height), '#111827')
    draw = ImageDraw.Draw(image)

    hue = sum(ord(char) for char in product.name) % 360
    for y in range(height):
        blend = y / height
        r = int(15 + (blend * 120))
        g = int((hue * 0.35 + 30 + blend * 90) % 256)
        b = int((hue + 80 + blend * 110) % 256)
        draw.line((0, y, width, y), fill=(r, g, b))

    draw.rounded_rectangle((40, 40, width - 40, height - 40), radius=40, fill=(255, 255, 255, 30))

    try:
        font = ImageFont.truetype('DejaVuSans.ttf', 42)
        small_font = ImageFont.truetype('DejaVuSans.ttf', 24)
    except OSError:
        font = ImageFont.load_default()
        small_font = ImageFont.load_default()

    lines = [product.name[:28], product.category.name]
    text_y = 320
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font if line == lines[0] else small_font)
        text_width = bbox[2] - bbox[0]
        draw.text(((width - text_width) / 2, text_y), line, fill='white', font=font if line == lines[0] else small_font)
        text_y += 60

    image.save(image_path)
    return f'products/{filename}'


def create_product(**kwargs):
    product = Product.objects.create(**kwargs)
    product.image = create_placeholder_image(product)
    product.save(update_fields=['image'])
    return product


class Command(BaseCommand):
    help = 'Seeds initial categories and products into the database'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding database with products and categories...')
        
        # Clear existing data
        Product.objects.all().delete()
        Category.objects.all().delete()

        # Create Categories
        electronics = Category.objects.create(
            name='Electronics',
            slug=slugify('electronics'),
            description='High quality consumer electronics, components and accessories.'
        )
        apparel = Category.objects.create(
            name='Apparel',
            slug=slugify('apparel'),
            description='Premium streetwear, activewear and fashion pieces.'
        )
        men = Category.objects.create(
            name='Men',
            slug='men',
            description='Men’s fashion, shoes, and accessories for every occasion.'
        )
        women = Category.objects.create(
            name='Women',
            slug='women',
            description='Women’s clothing, handbags, and lifestyle essentials.'
        )
        home = Category.objects.create(
            name='Home & Kitchen',
            slug='home-kitchen',
            description='Sophisticated home decor, kitchenware, and living essentials.'
        )
        beauty = Category.objects.create(
            name='Beauty',
            slug=slugify('beauty'),
            description='Beauty essentials for everyday care and premium routines.'
        )
        sports = Category.objects.create(
            name='Sports',
            slug=slugify('sports'),
            description='Training gear, sneakers and performance accessories.'
        )
        accessories = Category.objects.create(
            name='Accessories',
            slug=slugify('accessories'),
            description='Chic add-ons, bags, and travel-friendly essentials.'
        )

        # Create Products for Electronics
        create_product(
            name='AeroPod Max Wireless Headphones',
            slug=slugify('AeroPod Max Wireless Headphones'),
            description='Experience unmatched acoustic performance, spatial audio, active noise cancellation, and a sleek lightweight carbon fiber design.',
            price=299.99,
            stock=15,
            is_featured=True,
            category=electronics
        )
        create_product(
            name='Quantum mechanical keyboard',
            slug=slugify('Quantum mechanical keyboard'),
            description='Featuring ultra-responsive hot-swappable tactile switches, dynamic RGB per-key illumination, and full aluminum construction.',
            price=149.50,
            stock=25,
            is_featured=True,
            category=electronics
        )
        create_product(
            name='Titan Smart Watch Pro',
            slug=slugify('Titan Smart Watch Pro'),
            description='Always-on AMOLED display, comprehensive biometric monitoring (heart-rate, blood oxygen, sleep quality), and 7-day battery life.',
            price=199.00,
            stock=8,
            is_featured=True,
            category=electronics
        )

        # Create Products for Apparel
        create_product(
            name='Nomad Waterproof Windbreaker',
            slug=slugify('Nomad Waterproof Windbreaker'),
            description='A breathable, fully wind-resistant minimalist outerwear piece tailored with high-grade utility pockets and adjustable storm hood.',
            price=120.00,
            stock=30,
            is_featured=True,
            category=apparel
        )
        create_product(
            name='Ergonomic Mesh Knit Sneakers',
            slug=slugify('Ergonomic Mesh Knit Sneakers'),
            description='Engineered with responsive cloud cushioning, breathable organic mesh upper, and high-traction recycled rubber soles.',
            price=85.00,
            stock=4,
            is_featured=False,
            category=apparel
        )

        # Create Products for Men
        create_product(
            name='Revolution Tailored Blazer',
            slug=slugify('Revolution Tailored Blazer'),
            description='Sharp, structured blazer with stretch fabric and modern tailoring for office or evening wear.',
            price=149.00,
            stock=22,
            is_featured=True,
            category=men
        )
        create_product(
            name='Atlas Classic Leather Belt',
            slug=slugify('Atlas Classic Leather Belt'),
            description='Full-grain leather belt with brushed metal buckle and refined stitching details.',
            price=35.50,
            stock=40,
            is_featured=False,
            category=men
        )

        # Create Products for Women
        create_product(
            name='Luna Wrap Midi Dress',
            slug=slugify('Luna Wrap Midi Dress'),
            description='Elegant wrap dress with lightweight fabric, flattering silhouette, and delicate pleated detail.',
            price=88.00,
            stock=27,
            is_featured=True,
            category=women
        )
        create_product(
            name='Eclipse Shoulder Tote',
            slug=slugify('Eclipse Shoulder Tote'),
            description='Spacious everyday tote with contrast trim, soft leather handles, and internal organization pockets.',
            price=62.00,
            stock=33,
            is_featured=False,
            category=women
        )

        # Create Products for Home & Living
        create_product(
            name='Solace Amber Glass Candle',
            slug=slugify('Solace Amber Glass Candle'),
            description='Hand-poured natural soy wax blended with patchouli, amber wood, and vanilla essential oils. 50-hour clean burn time.',
            price=28.00,
            stock=50,
            is_featured=False,
            category=home
        )
        create_product(
            name='Aura Smart Ambient Light',
            slug=slugify('Aura Smart Ambient Light'),
            description='Elevate your living space with multi-zone dynamic color gradients, voice control, and automation schedule syncing.',
            price=69.99,
            stock=12,
            is_featured=True,
            category=home
        )

        # Create Products for Beauty
        create_product(
            name='Velvet Glow Serum Set',
            slug=slugify('Velvet Glow Serum Set'),
            description='A luxury skincare set with hyaluronic acid, vitamin C, and botanical extracts for dewy radiance.',
            price=45.00,
            stock=22,
            is_featured=False,
            category=beauty
        )
        create_product(
            name='Silk Satin Hair Mask',
            slug=slugify('Silk Satin Hair Mask'),
            description='Deep conditioning treatment with argan oil and silk protein for shine, softness, and frizz control.',
            price=32.00,
            stock=18,
            is_featured=True,
            category=beauty
        )

        # Create Products for Sports
        create_product(
            name='Trail Runner Performance Shorts',
            slug=slugify('Trail Runner Performance Shorts'),
            description='Lightweight stretch shorts with moisture-wicking fabric and secure zip pockets for running or gym workouts.',
            price=42.50,
            stock=27,
            is_featured=False,
            category=sports
        )
        create_product(
            name='PulseFit Smart Fitness Band',
            slug=slugify('PulseFit Smart Fitness Band'),
            description='Track your health metrics, workouts, and sleep with an IP68 water-resistant fitness band and live coaching goals.',
            price=79.99,
            stock=16,
            is_featured=True,
            category=sports
        )

        # Create Products for Accessories
        create_product(
            name='Nova Leather Crossbody Bag',
            slug=slugify('Nova Leather Crossbody Bag'),
            description='Minimal everyday bag with soft leather, adjustable strap, and interior organization pockets.',
            price=98.00,
            stock=20,
            is_featured=False,
            category=accessories
        )
        create_product(
            name='Luna Slim Wallet',
            slug=slugify('Luna Slim Wallet'),
            description='Compact RFID-blocking wallet with elegant stitching and enough cards for daily essentials.',
            price=34.00,
            stock=40,
            is_featured=True,
            category=accessories
        )

        self.stdout.write(self.style.SUCCESS('Database successfully seeded!'))
