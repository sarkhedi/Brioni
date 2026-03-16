from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User

class BlogPost(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blog_posts', null=True, blank=True)
    excerpt = models.TextField(max_length=300, blank=True, help_text="Short description for preview")
    content = models.TextField()
    image = models.ImageField(upload_to='blog/', blank=True, null=True)
    meta_description = models.CharField(max_length=160, blank=True, help_text="SEO meta description")
    is_featured = models.BooleanField(default=False, help_text="Show on homepage")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_url(self):
        return reverse('blog_detail', args=[self.slug])
    
    def get_excerpt(self):
        """Return excerpt or first 150 characters of content"""
        if self.excerpt:
            return self.excerpt
        return self.content[:150] + '...' if len(self.content) > 150 else self.content