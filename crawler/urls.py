from django.urls import path

from . import views

app_name = "crawler"

urlpatterns = [
    path("", views.search_form, name="search_form"),
    path("results/<int:crawl_run_id>/", views.search_results, name="search_results"),
    path("history/", views.crawl_history, name="crawl_history"),
]
