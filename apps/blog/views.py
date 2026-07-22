from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from .models import BlogPost


def list_posts(request):
    posts = BlogPost.objects.filter(is_published=True)
    page_obj = Paginator(posts, 9).get_page(request.GET.get('page'))
    return render(request, 'blog/list.html', {'page_obj': page_obj})


def detail(request, slug):
    post = get_object_or_404(BlogPost, slug=slug, is_published=True)
    return render(request, 'blog/detail.html', {'post': post})
