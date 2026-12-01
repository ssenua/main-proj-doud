from django.shortcuts import get_object_or_404, redirect, render

from .models import CrawlRun
from .services.crawl import run_crawl


def search_form(request):
    if request.method != "POST":
        return render(request, "crawler/search_form.html")

    url = request.POST.get("website_url", "").strip()
    term = request.POST.get("search_term", "").strip()

    if not url:
        return render(request, "crawler/search_form.html", {"error": "Please enter a website to crawl."})
    if not term:
        return render(request, "crawler/search_form.html", {"error": "Please enter a word or phrase to search for."})

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    run = run_crawl(url, term)
    return redirect("crawler:search_results", crawl_run_id=run.id)


def search_results(request, crawl_run_id):
    run = get_object_or_404(CrawlRun, id=crawl_run_id)
    return render(request, "crawler/search_results.html", {"crawl_run": run, "matches": run.matches.all()})


def crawl_history(request):
    return render(request, "crawler/crawl_history.html", {"runs": CrawlRun.objects.all()})
