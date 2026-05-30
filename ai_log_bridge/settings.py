import os
from pathlib import Path

# プロジェクトのルートディレクトリを定義
BASE_DIR = Path(__file__).resolve().parent.parent


# セキュリティ設定
# SECRET_KEY は環境変数から取得する（未設定時は開発用のフォールバック値）
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'dev-insecure-secret-key')

# DEBUG も環境変数で切り替え可能（本番では DJANGO_DEBUG=False を設定）
DEBUG = os.environ.get('DJANGO_DEBUG', 'True') == 'True'

# 本番環境ではドメイン名をリストで設定する
ALLOWED_HOSTS = []


# アプリケーション定義
INSTALLED_APPS = [
    # 管理画面を提供し、データを簡単に操作できるようにする
    'django.contrib.admin',
    # ログイン機能やユーザーの権限管理を提供する
    'django.contrib.auth',
    # 複数のモデル間で共通の関係を管理する仕組みを提供する
    'django.contrib.contenttypes',
    # ユーザーのセッション管理を提供する
    'django.contrib.sessions',
    # メッセージフレームワークを提供する（エラー通知など)
    'django.contrib.messages',
    # CSSや画像などの静的ファイルを管理する
    'django.contrib.staticfiles',
    # 自作アプリケーション
    'ai_analysis',
]

# ミドルウェア設定
# リクエストとレスポンスの処理を行うコンポーネント群
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'ai_log_bridge.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'ai_log_bridge.wsgi.application'
ASGI_APPLICATION = 'ai_log_bridge.asgi.application'


# DB設定
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('DB_NAME', 'ai_analysis_db'),
        'USER': os.environ.get('DB_USER', 'root'),
        'PASSWORD': os.environ.get('DB_PASSWORD', ''),
        'HOST': os.environ.get('DB_HOST', '127.0.0.1'),
        'PORT': os.environ.get('DB_PORT', '3306'),
    }
}


# カスタムバリデーターの作成可
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


LANGUAGE_CODE = 'ja'

TIME_ZONE = 'Asia/Tokyo'

USE_I18N = True

USE_TZ = True


# 開発時にWebブラウザからCSSや画像などの静的ファイルにアクセスするためのURL
STATIC_URL = 'static/'

# Djangoのモデルを作成する際、
# 主キー（Primary Key: PK）として明示的に指定されていないフィールドに対して、
# デフォルトでどのフィールド型を使うかを定義する設定
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
