from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # プロジェクト全体のURLディスパッチャ。
    # リクエストを各アプリケーションのurls.pyに振り分ける役割を果たす。
    # /api/aianalysis/ にアクセスが来たら、'ai_analysis.urls' ファイルに処理を引き渡す
    path('api/aianalysis/', include('ai_analysis.urls')), 
]
