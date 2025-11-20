from django.db import models
from django.utils import timezone

# ModelはDBとのやり取りを担当
class AiAnalysisLog(models.Model):

    # id int(11) NOT NULL AUTO_INCREMENT, PRIMARY KEY ('id')
    # Djangoが自動でidという主キーフィールドを作成するため、定義不要

    # 画像ファイルのPath  image_path varchar(255) DEFAULT NULL
    image_path = models.CharField(max_length=255, null=True, blank=True, db_column='image_path')

    # リクエスト成否  success tinyint(1) NOT NULL
    success = models.BooleanField()

    # エラーコード  message varchar(255) DEFAULT NULL
    # 成功："Success", 失敗："Error: [エラーコード]"
    message = models.CharField(max_length=255, null=True, blank=True)

    # 画像所属Class  class int(11) DEFAULT NULL
    class_id = models.IntegerField(null=True, blank=True, db_column='class')

    # 信頼性(成功時のみ)  confidence decimal (5,4) DEFAULT NULL
    confidence = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True, db_column='confidence')

    # リクエスト送信時刻  request_timestamp datetime (6) DEFAULT NULL
    request_timestamp = models.DateTimeField()

    # レスポンス受信時刻  response_timestamp datetime (6) DEFAULT NULL
    response_timestamp = models.DateTimeField()
    
    # テーブル名
    class Meta:
        db_table = 'ai_analysis_log'
    
    # 管理機能でDBログを識別しやすくするための文字列表現
    def __str__(self):
        return f"Log ID: {self.id} | Path: {self.image_path or 'N/A'}"
