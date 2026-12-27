from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from blogs.models import BlogPost


POSTS = [
    {
        'title': 'The quiet joy of a finished side project',
        'days_ago': 12,
        'text': """For the last few weeks, I have been building a small Django app after work and on weekends. Nothing flashy — just a place to keep notes, a login screen, and a few pages that finally work the way I imagined them.

The best part was not the moment the code compiled. It was the first time I opened the site, typed a note, refreshed the page, and saw it still there. Small proof that the idea had left my head and become something real.

I am learning that finishing is its own skill. It means choosing what not to build, writing the README, and resisting the urge to redesign the whole thing at 11 p.m.

So this is a small celebration of a small thing, done. What side project have you quietly finished lately?""",
    },
    {
        'title': 'Notes on designing with less',
        'days_ago': 33,
        'text': """I used to think a good interface was one with more: more sections, more buttons, more clever details. Lately I have been trying the opposite.

When I strip a page down to a headline, a short explanation, and one clear action, something interesting happens. The page gets easier to read, but the idea also gets sharper. If I cannot explain what a section is for, it probably does not need to be there.

Less does not mean empty. The spacing has to do more work. The type has to carry more feeling. A single accent color has to earn its place.

I am still practising. Every time I remove a feature, I worry that I have made the work too simple. Then someone uses it without asking a question, and I remember why I removed it. Good design often feels obvious only after the hard choices are gone.""",
    },
]


class Command(BaseCommand):
    help = (
        'Create the site owner (zhenhainie) and Kai demo accounts plus two '
        'starter blog posts. Existing accounts and posts are left untouched.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--password',
            default='blogdemo123',
            help='Password to use when creating the demo accounts.',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        password = options['password']

        owner, owner_created = User.objects.get_or_create(
            username='zhenhainie',
            defaults={
                'first_name': 'ZHEN HAI NIE',
                'email': 'zhenhainie@example.com',
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if owner_created:
            owner.set_password(password)
            owner.save()

        kai, kai_created = User.objects.get_or_create(
            username='kai',
            defaults={
                'first_name': 'Kai',
                'email': 'kai@example.com',
            },
        )
        if kai_created:
            kai.set_password(password)
            kai.save()

        created_posts = 0
        if not BlogPost.objects.exists():
            now = timezone.now()
            for post in POSTS:
                blog_post = BlogPost.objects.create(
                    title=post['title'],
                    text=post['text'],
                    owner=owner,
                )
                # auto_now_add cannot be passed in create(); set the display
                # date afterwards so the starter posts have a clear order.
                BlogPost.objects.filter(pk=blog_post.pk).update(
                    date_added=now - timedelta(days=post['days_ago'])
                )
                created_posts += 1

        self.stdout.write(self.style.SUCCESS('Demo blog is ready.'))
        if owner_created or kai_created:
            self.stdout.write(f'  Accounts created (password: {password})')
        else:
            self.stdout.write(
                '  Accounts: zhenhainie, kai already existed'
            )
        self.stdout.write(
            f'  Starter posts added: {created_posts} '
            f'(total posts: {BlogPost.objects.count()})'
        )
