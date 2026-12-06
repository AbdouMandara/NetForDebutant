"""Configuration Celery du projet.

Chargé depuis config/__init__.py : sans cette ligne, ``.delay()`` ne
trouverait jamais l'application et les tâches ne partiraient jamais.
"""
import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")

# Lit les clés CELERY_* de config.settings. Le chargement est différé :
# les réglages sont relus au premier usage, ce qui permet aux tests de
# forcer CELERY_TASK_ALWAYS_EAGER après l'initialisation de Django.
app.config_from_object("django.conf:settings", namespace="CELERY")

# Cherche un fichier tasks.py dans chaque application installée
# (ai_generator/tasks.py sera découvert automatiquement).
app.autodiscover_tasks()
