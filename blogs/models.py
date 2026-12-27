from django.conf import settings
from django.db import models
from django.urls import reverse


class BlogPost(models.Model):
    """A single public journal entry, owned by the user who wrote it."""

    title = models.CharField(max_length=200)
    text = models.TextField()
    date_added = models.DateTimeField(auto_now_add=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='blog_posts',
    )

    class Meta:
        ordering = ['-date_added', '-pk']
        verbose_name = 'blog post'
        verbose_name_plural = 'blog posts'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('post_detail', args=[self.pk])

    @property
    def reading_time(self):
        """A friendly estimate, with a minimum of one minute."""
        return max(1, round(len(self.text.split()) / 200))

    @property
    def author_name(self):
        return self.owner.get_full_name() or self.owner.get_username()
