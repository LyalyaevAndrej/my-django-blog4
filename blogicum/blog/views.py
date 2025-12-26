from django.shortcuts import get_object_or_404, redirect
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    UpdateView,
    ListView
)
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import get_user_model
from django.urls import reverse, reverse_lazy

from .forms import CommentCreateForm, ArticleCreateForm
from content.models import TopicModel, CommentModel, ArticleModel
from .utils import filter_published_content

User = get_user_model()
PAGINATION_COUNT = 10


# Главная страница
class HomePageView(ListView):
    model = ArticleModel
    template_name = 'content/home.html'
    context_object_name = 'articles_list'
    paginate_by = PAGINATION_COUNT
    queryset = filter_published_content(ArticleModel.objects)


# Страница категории
class CategoryPostsView(ListView):
    model = ArticleModel
    template_name = 'content/category_posts.html'
    context_object_name = 'articles_list'
    paginate_by = PAGINATION_COUNT

    def get_queryset(self):
        category_slug = self.kwargs['category_slug']
        category = get_object_or_404(
            TopicModel, 
            slug=category_slug,
            is_published=True
        )
        articles = filter_published_content(category.articles.all())
        return articles


# Детальная страница статьи
class ArticleDetailView(DetailView):
    model = ArticleModel
    template_name = 'content/article_detail.html'
    pk_url_kwarg = 'article_id'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentCreateForm()
        context['article_comments'] = (
            self.get_object().post_comments.select_related('author').all()
        )
        return context

    def get_object(self, queryset=None):
        article = get_object_or_404(ArticleModel, pk=self.kwargs.get(self.pk_url_kwarg))
        if self.request.user == article.author:
            return article
        return get_object_or_404(
            filter_published_content(ArticleModel.objects.all()),
            pk=self.kwargs.get(self.pk_url_kwarg)
        )


# Профиль пользователя
class UserProfileView(ListView):
    model = ArticleModel
    template_name = 'content/user_profile.html'
    paginate_by = PAGINATION_COUNT

    def get_queryset(self):
        user_profile = get_object_or_404(User, username=self.kwargs['username'])
        user_articles = user_profile.articles.all()
        if self.request.user != user_profile:
            user_articles = filter_published_content(user_articles)
        return user_articles

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user_profile'] = get_object_or_404(
            User, 
            username=self.kwargs['username']
        )
        return context


# Создание статьи
class ArticleCreateView(LoginRequiredMixin, CreateView):
    model = ArticleModel
    form_class = ArticleCreateForm
    template_name = 'content/article_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(
            'content:user_profile',
            args=[self.request.user.username]
        )


# Редактирование статьи
class ArticleEditView(LoginRequiredMixin, UpdateView):
    form_class = ArticleCreateForm
    model = ArticleModel
    template_name = 'content/article_form.html'
    pk_url_kwarg = 'article_id'

    def dispatch(self, request, *args, **kwargs):
        article = get_object_or_404(ArticleModel, pk=self.kwargs[self.pk_url_kwarg])
        if self.request.user != article.author:
            return redirect('content:article_detail',
                           article_id=self.kwargs[self.pk_url_kwarg])
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse('content:article_detail',
                       args=[self.kwargs[self.pk_url_kwarg]])


# Удаление статьи
class ArticleDeleteView(LoginRequiredMixin, DeleteView):
    model = ArticleModel
    success_url = reverse_lazy('content:home')
    pk_url_kwarg = 'article_id'
    template_name = 'content/article_form.html'

    def delete(self, request, *args, **kwargs):
        article = get_object_or_404(ArticleModel, pk=self.kwargs[self.pk_url_kwarg])
        if self.request.user != article.author:
            return redirect('content:home')
        return super().delete(request, *args, **kwargs)


# Добавление комментария
class CommentAddView(LoginRequiredMixin, CreateView):
    model = CommentModel
    form_class = CommentCreateForm
    template_name = 'content/comment_form.html'

    def form_valid(self, form):
        form.instance.post = get_object_or_404(ArticleModel, pk=self.kwargs['article_id'])
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('content:article_detail', args=[self.kwargs['article_id']])


# Удаление комментария
class CommentRemoveView(LoginRequiredMixin, DeleteView):
    model = CommentModel
    pk_url_kwarg = 'comment_id'
    template_name = 'content/comment_form.html'

    def delete(self, request, *args, **kwargs):
        comment = get_object_or_404(CommentModel, pk=self.kwargs[self.pk_url_kwarg])
        if self.request.user != comment.author:
            return redirect('content:article_detail', article_id=self.kwargs['article_id'])
        return super().delete(request, *args, **kwargs)

    def get_success_url(self):
        return reverse('content:article_detail', args=[self.kwargs['article_id']])


# Редактирование комментария
class CommentEditView(LoginRequiredMixin, UpdateView):
    model = CommentModel
    form_class = CommentCreateForm
    pk_url_kwarg = 'comment_id'
    template_name = 'content/comment_form.html'

    def dispatch(self, request, *args, **kwargs):
        comment = get_object_or_404(CommentModel, pk=self.kwargs[self.pk_url_kwarg])
        if self.request.user != comment.author:
            return redirect('content:article_detail', article_id=self.kwargs['article_id'])
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse('content:article_detail', args=[self.kwargs['article_id']])