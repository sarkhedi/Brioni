from .models import Category

def menu_links(request):

    # links = Category.objects.filter(parent=None).prefetch_related('children')
    # return dict(links=links)
    return {}