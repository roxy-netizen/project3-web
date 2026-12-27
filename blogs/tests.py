from datetime import timedelta

from django.contrib.auth import get_user_model
from django.template.defaultfilters import date as display_date
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost


class BlogAccessTests(TestCase):
    """The five requirements from the brief, expressed as tests."""

    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.owner = User.objects.create_user(
            username='zhenhainie',
            password='test-password-123',
            first_name='ZHEN HAI NIE',
        )
        cls.kai = User.objects.create_user(
            username='kai',
            password='test-password-123',
            first_name='Kai',
        )

        now = timezone.now()
        cls.older = BlogPost.objects.create(
            title='Older post',
            text='The older post has a complete, readable story.',
            owner=cls.owner,
        )
        BlogPost.objects.filter(pk=cls.older.pk).update(
            date_added=now - timedelta(days=5)
        )
        cls.newer = BlogPost.objects.create(
            title='Newer post',
            text='The newer post has a different, equally complete story.',
            owner=cls.owner,
        )
        BlogPost.objects.filter(pk=cls.newer.pk).update(
            date_added=now - timedelta(days=1)
        )
        cls.older.refresh_from_db()
        cls.newer.refresh_from_db()

    # --- public reading -------------------------------------------------

    def test_homepage_is_public_and_lists_every_post_newest_first(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        posts = list(response.context['posts'])
        self.assertEqual(posts, [self.newer, self.older])
        self.assertContains(response, 'Newer post')
        self.assertContains(response, 'Older post')

    def test_homepage_shows_each_post_title_and_date(self):
        response = self.client.get(reverse('home'))

        for post in (self.newer, self.older):
            self.assertContains(response, post.title)
            self.assertContains(
                response,
                display_date(post.date_added, 'M j, Y'),
            )
            self.assertContains(response, post.get_absolute_url())

    def test_post_detail_is_public_and_shows_the_full_text(self):
        response = self.client.get(
            reverse('post_detail', args=[self.newer.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.newer.title)
        self.assertContains(
            response,
            'The newer post has a different, equally complete story.',
        )

    def test_owner_is_stored_with_the_post(self):
        saved = BlogPost.objects.select_related('owner').get(
            pk=self.newer.pk
        )

        self.assertEqual(saved.owner, self.owner)
        self.assertEqual(saved.owner.username, 'zhenhainie')

    # --- signed-out visitors --------------------------------------------

    def test_guest_must_sign_in_before_adding_a_post(self):
        add_url = reverse('post_new')

        response = self.client.get(add_url)

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={add_url}",
        )

    def test_guest_must_sign_in_before_editing_a_post(self):
        edit_url = reverse('post_edit', args=[self.newer.pk])

        response = self.client.get(edit_url)

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={edit_url}",
        )

    # --- the author publishes and edits ---------------------------------

    def test_signed_in_author_publishes_a_post_owned_by_themselves(self):
        self.client.force_login(self.owner)

        response = self.client.post(
            reverse('post_new'),
            {
                'title': 'A freshly published post',
                'text': 'This is the new post in full.',
            },
        )

        post = BlogPost.objects.get(title='A freshly published post')
        self.assertEqual(post.owner, self.owner)
        self.assertRedirects(response, post.get_absolute_url())
        self.assertEqual(
            BlogPost.objects.filter(owner=self.owner).count(),
            3,
        )

        # Reload the saved record through the public detail view.
        detail = self.client.get(post.get_absolute_url())
        self.assertContains(detail, 'This is the new post in full.')
        self.assertEqual(
            BlogPost.objects.get(pk=post.pk).owner_id,
            self.owner.pk,
        )

    def test_signed_in_author_edits_the_same_post(self):
        self.client.force_login(self.owner)
        original_pk = self.newer.pk
        original_date = self.newer.date_added
        post_count = BlogPost.objects.count()

        response = self.client.post(
            reverse('post_edit', args=[original_pk]),
            {
                'title': 'Newer post, revised',
                'text': 'The revised story is saved in place.',
            },
        )

        self.assertRedirects(
            response,
            reverse('post_detail', args=[original_pk]),
        )
        self.assertEqual(BlogPost.objects.count(), post_count)

        updated = BlogPost.objects.get(pk=original_pk)
        self.assertEqual(updated.title, 'Newer post, revised')
        self.assertEqual(updated.text, 'The revised story is saved in place.')
        self.assertEqual(updated.owner, self.owner)
        self.assertEqual(updated.date_added, original_date)

        detail = self.client.get(updated.get_absolute_url())
        self.assertContains(detail, 'Newer post, revised')

    def test_edit_form_loads_the_existing_title_and_text(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            reverse('post_edit', args=[self.newer.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.newer.title)
        self.assertContains(response, self.newer.text)

    # --- a different signed-in author ------------------------------------

    def test_another_signed_in_user_cannot_edit_someone_elses_post(self):
        self.client.force_login(self.kai)

        response = self.client.post(
            reverse('post_edit', args=[self.newer.pk]),
            {
                'title': 'This change must be refused',
                'text': 'This text must never be saved.',
            },
        )

        self.assertEqual(response.status_code, 403)
        self.assertContains(
            response,
            'You can only edit posts you wrote.',
            status_code=403,
        )

        unchanged = BlogPost.objects.get(pk=self.newer.pk)
        self.assertEqual(unchanged.title, 'Newer post')
        self.assertEqual(
            unchanged.text,
            'The newer post has a different, equally complete story.',
        )
        self.assertEqual(unchanged.owner, self.owner)

    def test_another_signed_in_user_does_not_see_the_edit_button(self):
        self.client.force_login(self.kai)

        response = self.client.get(
            reverse('post_detail', args=[self.newer.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(
            response,
            reverse('post_edit', args=[self.newer.pk]),
        )
        self.assertContains(response, 'Only the author can edit this entry.')

    def test_author_does_see_the_edit_button(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            reverse('post_detail', args=[self.newer.pk])
        )

        self.assertContains(
            response,
            reverse('post_edit', args=[self.newer.pk]),
        )

    # --- misc ------------------------------------------------------------

    def test_blank_post_is_not_saved(self):
        self.client.force_login(self.owner)
        post_count = BlogPost.objects.count()

        response = self.client.post(
            reverse('post_new'),
            {'title': '   ', 'text': '   '},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(BlogPost.objects.count(), post_count)
        self.assertContains(response, 'Please add a title.')

    def test_sign_out_requires_post(self):
        self.client.force_login(self.owner)

        self.assertEqual(
            self.client.get(reverse('logout')).status_code,
            405,
        )

        response = self.client.post(reverse('logout'))

        self.assertRedirects(response, reverse('home'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_login_form_accepts_valid_credentials(self):
        response = self.client.post(
            reverse('login'),
            {
                'username': 'zhenhainie',
                'password': 'test-password-123',
            },
        )

        self.assertRedirects(response, reverse('home'))
        self.assertEqual(
            int(self.client.session['_auth_user_id']),
            self.owner.pk,
        )

    def test_missing_post_returns_a_404_page(self):
        response = self.client.get(
            reverse('post_detail', args=[99999])
        )

        self.assertEqual(response.status_code, 404)
        self.assertContains(response, 'This page wandered off.', status_code=404)

    def test_admin_can_add_a_post_and_owner_is_the_admin(self):
        User = get_user_model()
        admin_user = User.objects.create_superuser(
            username='admin',
            password='test-password-123',
            email='admin@example.com',
        )
        self.client.force_login(admin_user)

        response = self.client.post(
            reverse('admin:blogs_blogpost_add'),
            {
                'title': 'Added from the admin',
                'text': 'A short post written in the Django admin.',
            },
        )

        self.assertEqual(response.status_code, 302)
        post = BlogPost.objects.get(title='Added from the admin')
        self.assertEqual(post.owner, admin_user)
