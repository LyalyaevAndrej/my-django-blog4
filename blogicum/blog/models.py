"""Models."""
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.db import models

User = get_user_model()


class BasePublishModel(models.Model):
    """Base model for publishable items."""

    is_published = models.BooleanField(
        default=True,
        verbose_name='Опубликовано',
        help_text='Снимите галочку, чтобы скрыть публикацию.',
    )
    created_at = models.DateTimeField(
        verbose_name="Добавлено", auto_now_add=True
    )

    class Meta:
        abstract = True


class TitleBaseModel(models.Model):
    """Abstract model with title field."""

    title = models.CharField(max_length=256, verbose_name='Заголовок')

    class Meta:
        abstract = True


class PlaceModel(BasePublishModel):
    """Location model."""

    name = models.CharField(
        max_length=256,
        verbose_name='Название места'
    )

    class Meta:
        verbose_name = 'местоположение'
        verbose_name_plural = 'Местоположения'

    def __str__(self):
        return self.name


class TopicModel(BasePublishModel, TitleBaseModel):
    """Category model."""

    description = models.TextField(
        verbose_name='Описание'
    )

    slug = models.SlugField(
        unique=True,
        verbose_name='Идентификатор',
        help_text=(
            'Идентификатор страницы для URL; '
            'разрешены символы латиницы, цифры, дефис и подчёркивание.'
        )
    )

    class Meta:
        verbose_name = 'категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse(
            "content:topic_posts", kwargs={"topic_slug": self.slug}
        )


class ArticleModel(BasePublishModel, TitleBaseModel):
    """Post/article model."""

    content = models.TextField(
        verbose_name='Текст'
    )

    publish_date = models.DateTimeField(
        verbose_name='Дата и время публикации',
        help_text=(
            'Если установить дату и время в будущем — '
            'можно делать отложенные публикации.'
        )
    )

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Автор публикации'
    )

    location = models.ForeignKey(
        PlaceModel,
        blank=True,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='Местоположение'
    )

    category = models.ForeignKey(
        TopicModel,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='Категория'
    )

    image = models.ImageField(
        'Изображение',
        blank=True,
        upload_to='uploads/'
    )

    class Meta:
        verbose_name = 'публикация'
        verbose_name_plural = 'Публикации'
        ordering = ('-publish_date',)
        default_related_name = 'articles'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("content:article_detail", kwargs={"article_id": self.pk})


class CommentModel(models.Model):
    """Comment model."""
    
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Автор',
        related_name='user_comments',
    )
    post = models.ForeignKey(
        ArticleModel,
        on_delete=models.CASCADE,
        verbose_name='Статья',
        related_name='post_comments',
    )
    text = models.TextField(
        verbose_name='Текст комментария',
    )
    created_at = models.DateTimeField(
        verbose_name='Дата',
        auto_now_add=True,
    )

    class Meta:
        verbose_name = 'комментарий'
        verbose_name_plural = 'Комментарии'
        ordering = ('created_at',)

    def __str__(self):
        return f"Комментарий от {self.author}"