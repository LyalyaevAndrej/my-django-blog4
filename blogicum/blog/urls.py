from django.urls import path
from . import views

app_name = 'content'

urlpatterns = [
    path(
        '',
        views.HomePageView.as_view(),
        name='home'
    ),

    path(
        'articles/<int:article_id>/',
        views.ArticleDetailView.as_view(),
        name='article_detail'
    ),

    path(
        'category/<slug:category_slug>/',
        views.CategoryPostsView.as_view(),
        name='category_posts'
    ),

    path(
        'profile/<str:username>/',
        views.UserProfileView.as_view(),
        name='user_profile',
    ),

    path(
        'articles/create/',
        views.ArticleCreateView.as_view(),
        name='create_article'
    ),

    path(
        'articles/<int:article_id>/edit/',
        views.ArticleEditView.as_view(),
        name='edit_article',
    ),

    path(
        'articles/<int:article_id>/delete/',
        views.ArticleDeleteView.as_view(),
        name='delete_article',
    ),

    path(
        'articles/<int:article_id>/comment/',
        views.CommentAddView.as_view(),
        name='add_comment',
    ),

    path(
        'articles/<int:article_id>/edit_comment/<int:comment_id>/',
        views.CommentEditView.as_view(),
        name="edit_comment",
    ),

    path(
        'articles/<int:article_id>/delete_comment/<int:comment_id>/',
        views.CommentRemoveView.as_view(),
        name='delete_comment',
    ),
]