from django.core.management.base import BaseCommand
from apps.category.models import Category
from django.utils.text import slugify

class Command(BaseCommand):
    help = 'Populate initial categories for Mens Wear'

    def handle(self, *args, **kwargs):

        categories_data = {
            "Top Wear": [
                "Shirts", "T-Shirts", "Polo T-Shirts", "Formal Shirts",
                "Casual Shirts", "Hoodies", "Sweatshirts", "Jackets", "Blazers"
            ],
            "Bottom Wear": [
                "Jeans", "Trousers", "Chinos", "Formal Pants",
                "Cargo Pants", "Track Pants", "Shorts"
            ],
            "Suits & Formals": [
                "Suits", "2-Piece Suits", "3-Piece Suits", "Waistcoats", "Formal Blazers"
            ],
            "Ethnic Wear": [
                "Kurta", "Kurta Pajama", "Sherwani", "Nehru Jacket", "Indo-Western"
            ],
            "Winter Wear": [
                "Winter Jackets", "Coats", "Sweaters", "Cardigans"

            ],
            "Innerwear & Sleepwear": [
                "Vests", "Briefs", "Boxers", "Trunks", "Nightwear", "Pyjamas"
            ],
            "Footwear": [
                "Formal Shoes", "Casual Shoes", "Sneakers", "Loafers", "Sandals", "Slippers"
            ],
            "Accessories": [
                "Ties", "Bow Ties", "Socks", "Caps", "Watches"
            ]
        }

        self.stdout.write(self.style.WARNING('Starting to seed categories...'))

        for parent_name, subcategories in categories_data.items():

            parent_slug = slugify(parent_name)
            parent_cat, created = Category.objects.get_or_create(
                category_name=parent_name,
                defaults={'slug': parent_slug}
            )

            if created:
                self.stdout.write(self.style.SUCCESS(f'Created Parent: {parent_name}'))
            else:
                self.stdout.write(f'Existing Parent: {parent_name}')


            for sub_name in subcategories:


                sub_slug = slugify(sub_name)


                if Category.objects.filter(slug=sub_slug).exists():

                     sub_slug = f"{slugify(sub_name)}-{parent_slug}"

                sub_cat, sub_created = Category.objects.get_or_create(
                    category_name=sub_name,
                    parent=parent_cat,
                    defaults={'slug': sub_slug}
                )

                if sub_created:
                    self.stdout.write(self.style.SUCCESS(f'  - Added: {sub_name}'))
                else:
                    self.stdout.write(f'  - Skipped: {sub_name}')

        self.stdout.write(self.style.SUCCESS('All categories added successfully! 🚀'))