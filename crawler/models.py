from django.db import models


class CrawlRun(models.Model):
    STATUS_RUNNING = "running"
    STATUS_FINISHED = "finished"
    STATUS_FAILED = "failed"

    STATUS_CHOICES = [
        (STATUS_RUNNING, "Running"),
        (STATUS_FINISHED, "Finished"),
        (STATUS_FAILED, "Failed"),
    ]

    start_url = models.URLField()
    search_term = models.CharField(max_length=200)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_RUNNING
    )
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    pages_visited = models.PositiveIntegerField(default=0)
    matches_found = models.PositiveIntegerField(default=0)
    error_message = models.TextField(blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"Search for '{self.search_term}' on {self.start_url} ({self.status})"


class SearchMatch(models.Model):
    search_term = models.CharField(max_length=200)
    url = models.URLField()
    snippet = models.TextField(blank=True)
    match_count = models.PositiveIntegerField(default=1)
    crawl_run = models.ForeignKey(
        CrawlRun,
        on_delete=models.CASCADE,
        related_name="matches",
    )
    found_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-found_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["crawl_run", "url"], name="unique_match_per_page_per_run"
            )
        ]

    def __str__(self):
        return f'"{self.search_term}" found on {self.url}'
