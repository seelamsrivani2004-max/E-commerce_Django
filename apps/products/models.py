from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.conf import settings
from django.utils.text import slugify
import logging
from urllib.parse import quote_plus
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from apps.core.models import BaseModel

class Category(BaseModel):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='categories/', blank=True, null=True)
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='children')

    class Meta:
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name

class Product(BaseModel):
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True, default='')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text='Discount percent applied to preferred products',
    )
    preferred = models.BooleanField(default=False)
    stock = models.IntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    wishlisted_by = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name='wishlist')

    def __str__(self):
        return self.name

    @property
    def is_in_stock(self):
        return self.stock > 0

    @property
    def has_discount(self):
        return self.discount_percent and self.discount_percent > 0

    @property
    def discounted_price(self):
        if self.has_discount:
            discount_amount = (self.price * self.discount_percent / Decimal('100')).quantize(Decimal('0.01'))
            discounted = self.price - discount_amount
            return discounted if discounted > 0 else Decimal('0.00')
        return self.price

    def get_price(self):
        return self.discounted_price

    def _ensure_placeholder_file(self, rel_path):
        logger = logging.getLogger(__name__)
        media_root = getattr(settings, 'MEDIA_ROOT', None)
        if not media_root:
            return None

        output_path = Path(media_root) / rel_path
        output_path.parent.mkdir(parents=True, exist_ok=True)
        if output_path.exists():
            logger.debug(f"Placeholder already exists: {output_path}")
            return output_path

        width, height = 900, 900
        image = Image.new('RGB', (width, height), '#111827')
        draw = ImageDraw.Draw(image)

        hue = sum(ord(char) for char in self.name) % 360
        for y in range(height):
            blend = y / height
            r = int(15 + (blend * 120))
            g = int((hue * 0.35 + 30 + blend * 90) % 256)
            b = int((hue + 80 + blend * 110) % 256)
            draw.line((0, y, width, y), fill=(r, g, b))

        draw.rounded_rectangle((40, 40, width - 40, height - 40), radius=40, fill=(255, 255, 255, 25))

        try:
            title_font = ImageFont.truetype('DejaVuSans-Bold.ttf', 42)
            body_font = ImageFont.truetype('DejaVuSans.ttf', 22)
        except OSError:
            title_font = ImageFont.load_default()
            body_font = ImageFont.load_default()

        lines = [self.name[:28], self.category.name if self.category else 'Product']
        text_y = 320
        for index, line in enumerate(lines):
            font = title_font if index == 0 else body_font
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]
            draw.text(((width - text_width) / 2, text_y), line, fill='white', font=font)
            text_y += 60

        image.save(output_path, format='PNG')
        logger.info(f"Generated placeholder image: {output_path}")
        return output_path

    @property
    def display_image_url(self):
        # Prefer uploaded image when present and accessible
        try:
            if self.image and getattr(self.image, 'url', None):
                return self.image.url
        except Exception:
            # File may be missing from storage; fall through to generate placeholder
            pass

        # Generate or return a stable local placeholder under MEDIA_ROOT/products/
        filename = f"{slugify(self.name)}.png"
        rel_path = Path('products') / filename
        placeholder_path = self._ensure_placeholder_file(rel_path)
        if placeholder_path:
            media_url = getattr(settings, 'MEDIA_URL', '/media/')
            return f"{media_url.rstrip('/')}/{rel_path.as_posix()}"

        # Fallback to remote Unsplash if local placeholder generation failed
        fallback_query = quote_plus(f"{self.category.name} {self.name}" if self.category else self.name)
        return f"https://source.unsplash.com/900x900/?{fallback_query}"

    def generate_and_assign_placeholder(self):
        """Generate a local placeholder for this product and assign it to `image` if missing.

        Returns True if a placeholder was created/assigned, False otherwise.
        """
        # If product has a valid image file, skip
        try:
            if self.image and getattr(self.image, 'path', None) and Path(self.image.path).exists():
                return False
        except Exception:
            pass

        filename = f"{slugify(self.name)}.png"
        rel_path = Path('products') / filename
        placeholder_path = self._ensure_placeholder_file(rel_path)
        if placeholder_path:
            # Assign the relative path (MEDIA_ROOT relative) to image field and save
            self.image.name = rel_path.as_posix()
            self.save(update_fields=['image'])
            logging.getLogger(__name__).info(f"Assigned placeholder to product {self.id}: {self.image.name}")
            return True
        return False

class ProductImage(BaseModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/gallery/')

    def __str__(self):
        return f"{self.product.name} Image"

class Review(BaseModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField()

    def __str__(self):
        return f"{self.user.username}'s review on {self.product.name}"
