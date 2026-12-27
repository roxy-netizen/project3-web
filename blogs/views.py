from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from .forms import PostCreateForm, PostEditForm
from .models import BlogPost


class HomeView(ListView):
    """The public homepage: author introduction plus every post by date."""

    model = BlogPost
    template_name = 'blogs/home.html'
    context_object_name = 'posts'

    def get_queryset(self):
        return BlogPost.objects.select_related('owner')


class PostDetailView(DetailView):
    """A public, full-text view of one post."""

    model = BlogPost
    template_name = 'blogs/post_detail.html'
    context_object_name = 'post'

    def get_queryset(self):
        return BlogPost.objects.select_related('owner')


class PostCreateView(LoginRequiredMixin, CreateView):
    """Publish one new post with the signed-in user as its owner."""

    model = BlogPost
    form_class = PostCreateForm
    template_name = 'blogs/post_form.html'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, 'Your post is live.')
        return response


class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Edit an existing post only for the user who owns it.

    LoginRequiredMixin handles guests first. UserPassesTestMixin then calls
    ``test_func`` during dispatch, before the form is instantiated or
    validated, so another signed-in user can never process an edit.
    """

    model = BlogPost
    form_class = PostEditForm
    template_name = 'blogs/post_form.html'

    def test_func(self):
        return self.get_object().owner_id == self.request.user.id

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            raise PermissionDenied('You can only edit posts you wrote.')
        return super().handle_no_permission()

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Your changes are saved.')
        return response


@require_POST
def sign_out(request):
    """Sign out through a POST request and return to the homepage."""
    logout(request)
    messages.success(request, "You're signed out. See you soon.")
    return redirect('home')


def permission_denied(request, exception):
    """Render a friendly 403 page, including the refusal reason."""
    reason = str(exception) or "You don't have permission to view this page."
    return render(request, '403.html', {'reason': reason}, status=403)


def page_not_found(request, exception):
    """Render the custom 404 page."""
    return render(request, '404.html', status=404)
