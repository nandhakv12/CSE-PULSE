from apscheduler.schedulers.background import BackgroundScheduler
from config import RSS_INTERVAL_HOURS, SCHOLAR_INTERVAL_HOURS

scheduler = BackgroundScheduler()


def init_scheduler():
    """Register all collector jobs and start the scheduler."""
    from collectors.ubnow_rss      import collect as collect_ubnow
    from collectors.google_scholar import collect as collect_scholar

    scheduler.add_job(
        collect_ubnow,
        trigger="interval",
        hours=RSS_INTERVAL_HOURS,
        id="ubnow_rss",
        replace_existing=True,
    )

    scheduler.add_job(
        collect_scholar,
        trigger="interval",
        hours=SCHOLAR_INTERVAL_HOURS,
        id="google_scholar",
        replace_existing=True,
    )

    scheduler.start()
    return scheduler
