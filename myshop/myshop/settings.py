
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-q7@m2p5=4wmdqv(o!e_$wjn=n5j=14sous$fst0hd$e)dbh4h#'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = [
    'localhost',
    '127.0.0.1',
    '192.168.2.7',  # 添加你的本机 IP
]


# Application definition

INSTALLED_APPS = [
    'simpleui',  # 必须放在最前面
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'market',
    
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'myshop.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'myshop.wsgi.application'


# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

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


# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

#可视化后端样式设置
LANGUAGE_CODE = 'zh-hans'          # 简体中文
TIME_ZONE = 'Asia/Shanghai'        # 中国时区
USE_I18N = True                    # 启用国际化
USE_L10N = True                    # 启用本地化
USE_TZ = False                    # 时区支持（根据需要）


import os
MEDIA_URL = '/media/'  #MEDIA_URL 是用户访问这些文件时，URL 的公共路径前缀。
# 这是访问上传文件（比如图片）时的URL前缀。  
# 当你在网页里访问图片时，路径会是 http://你的域名/media/图片名

MEDIA_ROOT = os.path.join(BASE_DIR, 'media')  #MEDIA_ROOT 是告诉 Django 上传的媒体文件（图片、音频、视频等）放到你电脑/服务器哪个目录里。
# 这是图片上传后实际保存在你服务器上的本地路径。  
# os.path.join 会把你的项目根目录 BASE_DIR 和 'media' 组合成完整路径。  
# 例如，如果 BASE_DIR 是 /home/user/myproject，那么 MEDIA_ROOT 就是 /home/user/myproject/media


WECHAT_APPID = 'wx8341c6162cea21d5'#微信小程序appID
WECHAT_SECRET = 'ffd92c27baaaf18534408be98400a9c2'#微信小程序APP密钥


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATIC_URL = 'static/'

# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
