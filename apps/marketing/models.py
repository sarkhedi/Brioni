from django.db import models

class Banner(models.Model):
    POSITION_CHOICES = (
        ('Home_Top', 'Homepage Top (Hero)'),
        ('Home_Middle', 'Homepage Middle'),
        ('Category_Page', 'Category Page'),
    )

    title = models.CharField(max_length=100)
    image = models.ImageField(upload_to='banners/')
    link = models.CharField(max_length=200, blank=True, help_text="Link to redirect when clicked")
    position = models.CharField(max_length=50, choices=POSITION_CHOICES)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
