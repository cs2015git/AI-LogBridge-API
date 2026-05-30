"""
分析処理のオーケストレーション層。

外部API呼び出し・レスポンス解析・ログエンティティの組み立て・DB永続化・
例外ハンドリングをここに集約し、views.py(HTTPの責務)から分離する。
"""
import sys
import requests
from decimal import Decimal
from django.utils import timezone

from .models import AiAnalysisLog

# 外部分析API(モック)のエンドポイント
MOCK_API_URL = "http://127.0.0.1:8000/api/aianalysis/mock/ai/analyze/"

# 入力検証失敗時のメッセージ接頭辞
_INVALID_PREFIX = "Error: Request parsing failed - "


def save_invalid_request_log(error):
    """入力検証失敗ログをDBに保存し、保存したメッセージを返す。"""
    log_entry = AiAnalysisLog()
    log_entry.success = False
    log_entry.message = f"{_INVALID_PREFIX}{error}"
    log_entry.request_timestamp = timezone.now()
    log_entry.response_timestamp = timezone.now()
    log_entry.save()
    return log_entry.message


def analyze_and_log(image_path):
    """外部APIを呼び出し結果をDBに保存。(status_code, body_dict) を返す。"""
    log_entry = AiAnalysisLog()
    log_entry.image_path = image_path

    try:
        # リクエスト送信時刻
        log_entry.request_timestamp = timezone.now()

        # API呼び出し
        request_body = {'image_path': image_path}
        response = requests.post(MOCK_API_URL, json=request_body, timeout=10)

        # レスポンス受信時刻
        log_entry.response_timestamp = timezone.now()

        # HTTPステータスコードをチェック
        if not response.ok:
            log_entry.success = False
            log_entry.message = f"HTTP Error: {response.status_code} - {response.text[:100]}"
        else:
            # JSONレスポンス解析
            api_response = response.json()

            if api_response.get('success'):
                # 成功時
                log_entry.success = True
                log_entry.message = api_response.get('message', 'success')

                estimated_data = api_response.get('estimated_data', {})
                confidence_value = estimated_data.get('confidence')

                log_entry.class_id = estimated_data.get('class')

                if confidence_value is not None:
                    log_entry.confidence = Decimal(str(confidence_value))
            else:
                # 失敗時
                log_entry.success = False
                log_entry.message = api_response.get('message', 'Unknown API Failure')

        # DB保存
        log_entry.save()

        return 200, {
            'success': log_entry.success,
            'message': log_entry.message,
            'class_id': log_entry.class_id,
            'confidence': log_entry.confidence,
        }

    except requests.exceptions.RequestException as ex:
        # 接続エラー、タイムアウトなど
        log_entry.success = False
        log_entry.message = f"Connection Error: {type(ex).__name__} - {ex}"

    except Exception as ex:
        # 予期せぬ致命的なエラー(不正なJSON応答など)
        log_entry.success = False
        exc_tb = sys.exc_info()[2]
        log_entry.message = f"Fatal System Error: {ex.__class__.__name__} in file:{exc_tb.tb_lineno} - {ex}"

    # 接続エラーなどで response_timestamp が取得できなかった場合は現在時刻で上書き
    if log_entry.response_timestamp is None:
        log_entry.response_timestamp = timezone.now()

    log_entry.save()

    return 500, {
        'success': False,
        'message': 'An internal server error occurred.',
        'detail': log_entry.message,
    }
