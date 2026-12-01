from django.contrib import admin

from .models import CrawlRun, SearchMatch


@admin.register(SearchMatch)
class SearchMatchAdmin(admin.ModelAdmin):
    list_display = ("search_term", "url", "match_count", "found_at")
    search_fields = ("search_term", "url", "snippet")


@admin.register(CrawlRun)
class CrawlRunAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "start_url",
        "search_term",
        "status",
        "pages_visited",
        "matches_found",
        "started_at",
    )
    list_filter = ("status",)
