from django.urls import path
from . import views

# アプリケーション内のURLディスパッチャ。
# /api/aianalysis/analyze/ にアクセスが来たら、views.analyze_image 関数に処理を引き渡す
# このアプリを分離して、他のプロジェクトでも再利用可能
urlpatterns = [
    # メインAPIのエンドポイント
    path('analyze/', views.analyze_image, name='analyze_image'),
    
    # モックAPIのエンドポイント
    path('mock/ai/analyze/', views.mock_analyze, name='mock_analyze'),
]