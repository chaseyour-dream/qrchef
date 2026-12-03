"""
WSGI config for myproject project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.1/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')

application = get_wsgi_application()


def _prepare_demo_database():
    """On the hosted demo, make sure the SQLite database is migrated and has sample data.

    Render's free instances start from a fresh copy of the build on every restart, so the
    demo data is (re)created here when the database is empty. Skipped for PostgreSQL or
    when LOAD_DEMO_DATA=false.
    """
    from django.conf import settings
    if os.environ.get('LOAD_DEMO_DATA', 'true').lower() != 'true':
        return
    if 'sqlite3' not in settings.DATABASES['default']['ENGINE']:
        return
    try:
        from django.core.management import call_command
        call_command('migrate', interactive=False, verbosity=0)
        import sys
        sys.path.append(str(settings.BASE_DIR))
        import create_superuser
        create_superuser.create_superuser()
        create_superuser.load_demo_data()
    except Exception as exc:  # never stop the site from starting
        print(f"Demo data setup skipped: {exc}")


if os.environ.get('DJANGO_SETTINGS_MODULE') == 'myproject.settings_production':
    _prepare_demo_database()
