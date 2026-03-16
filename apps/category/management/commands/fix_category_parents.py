from django.core.management.base import BaseCommand
from apps.category.models import Category

class Command(BaseCommand):
    help = 'Fix category parent-child relationships'

    def handle(self, *args, **kwargs):
        self.stdout.write("=== FIXING CATEGORY PARENT RELATIONSHIPS ===\n")
        
        # Define parent-child mappings
        mappings = {
            'shirts': ['formal-shirts', 'casual-shirts'],
            'suits': ['suits-formals', '2-piece-suits', '3-piece-suits'],
            't-shirts': ['polo-t-shirts'],
            'bottom-wear': ['jeans', 'trousers', 'chinos', 'cargo-pants'],
            'ethnic-wear': ['kurta', 'sherwani'],
            'footwear': ['formal-shoes', 'sneakers', 'casual-shoes'],
            'accessories': ['watches', 'belts', 'wallets', 'bags'],
        }
        
        fixed_count = 0
        
        for parent_slug, child_slugs in mappings.items():
            try:
                parent_cat = Category.objects.get(slug=parent_slug)
                self.stdout.write(f"\n📁 Parent: {parent_cat.category_name} ('{parent_slug}')")
                
                for child_slug in child_slugs:
                    try:
                        child_cat = Category.objects.get(slug=child_slug)
                        
                        if child_cat.parent != parent_cat:
                            child_cat.parent = parent_cat
                            child_cat.save()
                            self.stdout.write(f"   ✓ Fixed: {child_cat.category_name} → parent set to '{parent_slug}'")
                            fixed_count += 1
                        else:
                            self.stdout.write(f"   ✓ OK: {child_cat.category_name} (already has correct parent)")
                    
                    except Category.DoesNotExist:
                        self.stdout.write(f"   ✗ Skip: '{child_slug}' not found")
            
            except Category.DoesNotExist:
                self.stdout.write(f"\n✗ Parent category '{parent_slug}' not found, skipping...")
        
        self.stdout.write(f"\n\n=== SUMMARY ===")
        self.stdout.write(self.style.SUCCESS(f"✓ Fixed {fixed_count} category relationships"))
        
        self.stdout.write("\n=== VERIFYING ===")
        # Show some examples
        test_cats = ['shirts', 'suits', 't-shirts']
        for slug in test_cats:
            try:
                cat = Category.objects.get(slug=slug)
                children = Category.objects.filter(parent=cat)
                direct = cat.products.count()
                in_children = sum([c.products.count() for c in children])
                self.stdout.write(f"'{slug}': {direct} direct + {in_children} in {children.count()} subcategories = {direct + in_children} total")
            except Category.DoesNotExist:
                pass
