from .repositories import ArticleRepository, CommentRepository
from datetime import datetime, timedelta
from django.utils import timezone
from django.db.models import Q, F, Count
from models import Article, Comment


class ArticleRepository:
    @staticmethod
    def get_all():
        return Article.objects.all()
    
    @staticmethod
    def get_by_id(article_id: int):
        return Article.objects.filter(id=article_id).first()
    
    @staticmethod
    def get_by_title_exact(title: str):
        return Article.objects.filter(title__exact=title)
    
    @staticmethod
    def search_by_title(title_part: str):
        return Article.objects.filter(title__icontains=title_part)
    
    @staticmethod
    def get_before_date(dt: datetime):
        return Article.objects.filter(created_at__lt=dt)
    
    @staticmethod
    def get_after_date(dt: datetime):
        return Article.objects.filter(created_at__gt=dt)
    
    @staticmethod
    def get_between_dates(start: datetime, end: datetime):
        return Article.objects.filter(created_at__range=(start, end))
    
    @staticmethod
    def get_ordered_by_date_desc():
        return Article.objects.order_by("-created_at")
    
    @staticmethod
    def get_latest(limit: int = 5):
        return Article.objects.order_by("-created_at")[:limit]
    
    @staticmethod
    def get_by_title_starts_with(prefix: str):
        return Article.objects.filter(title__startswith=prefix)
    
    @staticmethod
    def get_by_title_ends_with(suffix: str):
        return Article.objects.filter(title__endswith=suffix)
    
    @staticmethod
    def get_content_longer_than(length: int):
        return Article.objects.annotate(len=Count("content")).filter(len__gt=length)
    
    @staticmethod
    def get_today_articles():
        return Article.objects.filter(created_at__date=timezone.localdate())
    
    @staticmethod
    def exclude_title(title: str):
        return Article.objects.exclude(title=title)

    
    @staticmethod
    def search_title_or_content(keyword: str):
        return Article.objects.filter(
            Q(title__icontains=keyword) |
            Q(content__icontains=keyword)
        )
    
    @staticmethod
    def get_by_title_or_date_range(title: str, start: datetime, end: datetime):
        return Article.objects.filter(
            Q(title__icontains=title) | 
            Q(created_at__range=(start, end))
        )

    @staticmethod
    def get_recent_with_keyword(keyword: str, days: int = 7):
        since = timezone.now() - timedelta(days=days)
        return Article.objects.filter(
            created_at__gte=since
        ).filter(
            Q(title__icontains=keyword) | 
            Q(content__icontains=keyword)
        )

    @staticmethod
    def exclude_title_and_old_articles(title_keyword: str, days: int = 30):
        since = timezone.now() - timedelta(days=days)
        return Article.objects.filter(
            created_at__gte=since
        ).exclude(
            title__icontains=title_keyword
        )

    @staticmethod
    def complex_search(title_kw: str, content_kw: str, before_date: datetime):
        return Article.objects.filter(
            Q(title__icontains=title_kw) | Q(content__icontains=content_kw),
            created_at__lt=before_date
        )

    
    @staticmethod
    def get_with_comment_count():
        return Article.objects.annotate(comment_count=Count("comments"))

    @staticmethod
    def get_articles_with_more_than_n_comments(n: int):
        return Article.objects.annotate(num=Count("comments")).filter(num__gt=n)

    @staticmethod
    def get_articles_without_comments():
        return Article.objects.annotate(num=Count("comments")).filter(num=0)

    @staticmethod
    def get_popular_articles(min_comments: int = 5):
        return Article.objects.annotate(
            comment_count=Count("comments")
        ).filter(
            comment_count__gte=min_comments
        ).order_by("-comment_count")


class CommentRepository:
    @staticmethod
    def get_all():
        return Comment.objects.all()
    
    @staticmethod
    def get_by_article(article_id: int):
        return Comment.objects.filter(article_id=article_id)
    
    @staticmethod
    def get_recent(limit: int = 10):
        return Comment.objects.order_by("-created_at")[:limit]
    
    @staticmethod
    def search_content(keyword: str):
        return Comment.objects.filter(content__icontains=keyword)
    
    @staticmethod
    def get_by_date_range(start: datetime, end: datetime):
        return Comment.objects.filter(created_at__range=(start, end))
    
    @staticmethod
    def get_today_comments():
        return Comment.objects.filter(created_at__date=timezone.localdate())

    # === Q Object Tasks ===
    
    @staticmethod
    def search_by_article_title_or_comment_content(keyword: str):
        return Comment.objects.filter(
            Q(article__title__icontains=keyword) |
            Q(content__icontains=keyword)
        )

    @staticmethod
    def get_comments_for_articles_with_title(title_keyword: str):
        return Comment.objects.filter(
            article__title__icontains=title_keyword
        )

    @staticmethod
    def get_recent_comments_on_old_articles(comment_days: int = 7, article_days: int = 30):
        comment_since = timezone.now() - timedelta(days=comment_days)
        article_before = timezone.now() - timedelta(days=article_days)
        return Comment.objects.filter(
            created_at__gte=comment_since,
            article__created_at__lt=article_before
        )

    
    @staticmethod
    def get_comments_on_same_day_as_article():
        return Comment.objects.filter(
            created_at__date=F("article__created_at__date")
        )

    @staticmethod
    def get_comments_within_hours_of_article(hours: int = 24):
        return Comment.objects.filter(
            created_at__lte=F("article__created_at") + timedelta(hours=hours),
            created_at__gte=F("article__created_at")
        )


class AdvancedQueries:
    @staticmethod
    def get_articles_with_recent_activity(days: int = 7):
        since = timezone.now() - timedelta(days=days)
        return Article.objects.filter(
            comments__created_at__gte=since
        ).distinct()

    @staticmethod
    def get_articles_by_engagement(min_comments: int = 3, keyword: str = ""):
        qs = Article.objects.annotate(num=Count("comments")).filter(num__gte=min_comments)
        if keyword:
            qs = qs.filter(title__icontains=keyword)
        return qs

    @staticmethod
    def get_trending_articles(days: int = 7, min_comments: int = 2):
        since = timezone.now() - timedelta(days=days)
        return Article.objects.filter(
            created_at__gte=since
        ).annotate(
            num=Count("comments")
        ).filter(
            num__gte=min_comments
        ).order_by("-num")

    @staticmethod
    def search_all(keyword: str):
        return Article.objects.filter(
            Q(title__icontains=keyword) |
            Q(content__icontains=keyword) |
            Q(comments__content__icontains=keyword)
        ).distinct()
