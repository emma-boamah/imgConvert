from django import forms
from django.core.exceptions import ValidationError
import re

class BlogArticleForm(forms.Form):
    title = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'Enter article title'
        })
    )
    slug = forms.SlugField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'article-slug'
        })
    )
    summary = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500',
            'rows': 3,
            'placeholder': 'Brief summary of the article'
        })
    )
    template_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'blog/article_template.html'
        })
    )
    content = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500',
            'rows': 15,
            'placeholder': 'Article content (HTML allowed)'
        }),
        required=False
    )
    meta_description = forms.CharField(
        max_length=160,
        widget=forms.TextInput(attrs={
            'class': 'mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'SEO meta description (160 characters max)'
        }),
        required=False
    )
    keywords = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'SEO keywords, separated by commas'
        }),
        required=False
    )
    
    def clean_slug(self):
        slug = self.cleaned_data['slug']
        if not re.match(r'^[a-z0-9-]+$', slug):
            raise ValidationError('Slug can only contain lowercase letters, numbers, and hyphens.')
        return slug

class AdSenseSettingsForm(forms.Form):
    publisher_id = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'ca-pub-xxxxxxxxxx'
        }),
        required=False
    )
    ad_unit_id = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'xxxxxxxxxx'
        }),
        required=False
    )
    auto_ads_enabled = forms.BooleanField(
        widget=forms.CheckboxInput(attrs={
            'class': 'h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded'
        }),
        required=False
    )
    ads_txt_content = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500',
            'rows': 5,
            'placeholder': 'google.com, pub-xxxxxxxxxx, DIRECT, f08c47fec0942fa0'
        }),
        required=False,
        help_text="Content for ads.txt file (AdSense compliance)"
    )

class SiteSettingsForm(forms.Form):
    site_title = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500'
        })
    )
    site_description = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500',
            'rows': 3
        })
    )
    contact_email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500'
        })
    )
    google_analytics_id = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'G-XXXXXXXXXX'
        }),
        required=False
    )
