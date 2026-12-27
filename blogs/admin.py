from django.contrib import admin

from .models import BlogPost
from .site_profile import SITE_PROFILE


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'date_added')
    list_filter = ('owner', 'date_added')
    search_fields = ('title', 'text', 'owner__username')
    readonly_fields = ('date_added',)
    exclude = ('owner',)
    date_hierarchy = 'date_added'
    ordering = ('-date_added',)
    list_per_page = 20

    def save_model(self, request, obj, form, change):
        # A new post added in the admin belongs to the admin who wrote it.
        if not change and obj.owner_id is None:
            obj.owner = request.user
        super().save_model(request, obj, form, change)


admin.site.site_header = f"{SITE_PROFILE['name']}'s Notebook admin"
admin.site.site_title = 'Notebook admin'
admin.site.index_title = 'The writing room'
