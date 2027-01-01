"""Configuration Porte-Voix. Les valeurs sensibles viennent de variables d'environnement,
éventuellement chargées depuis le fichier .env (voir .env.example)."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# .env : une ligne CLE=valeur ; les variables déjà définies dans l'environnement priment.
_env = BASE_DIR / ".env"
if _env.exists():
    for _ligne in _env.read_text(encoding="utf-8").splitlines():
        if "=" in _ligne and not _ligne.lstrip().startswith("#"):
            _cle, _valeur = _ligne.split("=", 1)
            os.environ.setdefault(_cle.strip(), _valeur.strip().strip("'\""))

DEBUG = os.environ.get("DEBUG", "1") == "1"
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-uniquement-a-changer" if DEBUG else None)
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY doit être défini en production")
ALLOWED_HOSTS = os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
CSRF_TRUSTED_ORIGINS = [f"https://{h}" for h in ALLOWED_HOSTS]

# URL publique, utilisée dans les liens des emails
SITE_URL = os.environ.get("SITE_URL", "http://localhost:8000")
# Lien vers le kit du parent délégué (PDF)
KIT_URL = os.environ.get("KIT_URL", "")
# Contact RGPD affiché sur le formulaire
CONTACT_RGPD = os.environ.get("CONTACT_RGPD", "contact@ape.example")
MAX_REPRESENTANTS = 4
# Année scolaire affichée : 2027 donne "2027-2028" (facultative ; rien n'est affiché si vide)
_annee = os.environ.get("ANNEE_SCOLAIRE", "")
ANNEE_SCOLAIRE = f"{int(_annee)}-{int(_annee) + 1}" if _annee else ""

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django_otp",
    "django_otp.plugins.otp_email",
    "representants",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django_otp.middleware.OTPMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "portevoix.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "portevoix.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.environ.get("DB_PATH", BASE_DIR / "db.sqlite3"),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
]

LANGUAGE_CODE = "fr-fr"
TIME_ZONE = "Europe/Paris"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Emails : console en dev, SMTP en production (voir README, section Emails)
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "Porte-Voix <noreply@ape.example>")
# Adresse de réponse des emails aux parents (facultative ; sinon les réponses vont à l'expéditeur)
REPLY_TO = os.environ.get("REPLY_TO", "")
# Code de connexion à l'admin (django-otp, appareil email créé automatiquement)
OTP_EMAIL_SUBJECT = "[Porte-Voix] Code de connexion : {token}"
OTP_EMAIL_BODY_TEMPLATE = "Votre code de connexion à l'administration Porte-Voix : {{ token }}\n\nValable 5 minutes. Si vous n'êtes pas à l'origine de cette demande, changez votre mot de passe."
if os.environ.get("EMAIL_HOST"):
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_HOST = os.environ["EMAIL_HOST"]
    EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
    EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
    EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
    EMAIL_USE_TLS = True
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Erreurs et avertissements sur stderr (log uWSGI sur Alwaysdata), y compris avec DEBUG=0
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"stderr": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["stderr"], "level": "WARNING"},
}

if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
