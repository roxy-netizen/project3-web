from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    """Shared field setup for the two visible post-writing forms."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['title'].error_messages['required'] = (
            'Please add a title.'
        )
        self.fields['text'].error_messages['required'] = (
            'Please write something before publishing.'
        )

    class Meta:
        model = BlogPost
        fields = ['title', 'text']
        labels = {
            'title': 'Title',
            'text': 'Story',
        }
        widgets = {
            'title': forms.TextInput(
                attrs={
                    'class': 'field__input',
                    'placeholder': 'Give your post a title',
                    'autocomplete': 'off',
                    'maxlength': 200,
                    'autofocus': True,
                }
            ),
            'text': forms.Textarea(
                attrs={
                    'class': 'field__textarea',
                    'placeholder': 'Tell the story…',
                    'rows': 16,
                    'spellcheck': 'true',
                }
            ),
        }

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if not title:
            raise forms.ValidationError('Please add a title.')
        return title

    def clean_text(self):
        text = self.cleaned_data['text'].strip()
        if not text:
            raise forms.ValidationError(
                'Please write something before publishing.'
            )
        return text


class PostCreateForm(BlogPostForm):
    """The 'new post' form; the view attaches the signed-in owner."""


class PostEditForm(BlogPostForm):
    """The 'edit post' form; it is loaded with the existing BlogPost."""


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Username',
        widget=forms.TextInput(
            attrs={
                'class': 'field__input',
                'placeholder': 'Your username',
                'autocomplete': 'username',
                'autofocus': True,
            }
        ),
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(
            attrs={
                'class': 'field__input',
                'placeholder': 'Your password',
                'autocomplete': 'current-password',
            }
        ),
    )
