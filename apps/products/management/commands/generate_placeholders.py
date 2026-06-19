from django.core.management.base import BaseCommand
from apps.products.models import Product
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Generate and assign local placeholder images for products missing images'

    def handle(self, *args, **options):
        self.stdout.write('Scanning products to generate placeholders...')
        products = Product.objects.all()
        total = products.count()
        created = 0
        skipped = 0
        for p in products:
            try:
                changed = p.generate_and_assign_placeholder()
                if changed:
                    created += 1
                    self.stdout.write(self.style.SUCCESS(f'Generated for: {p.name}'))
                else:
                    skipped += 1
            except Exception as e:
                logger.exception('Error generating placeholder for %s', p.name)
                self.stdout.write(self.style.ERROR(f'Error for {p.name}: {e}'))

        self.stdout.write(self.style.NOTICE(f'Total products: {total}'))
        self.stdout.write(self.style.SUCCESS(f'Placeholders created: {created}'))
        self.stdout.write(self.style.WARNING(f'Products skipped (had images): {skipped}'))
