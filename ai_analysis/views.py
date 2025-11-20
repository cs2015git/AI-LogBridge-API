from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils import timezone
from .models import AiAnalysisLog
import json
import requests
from decimal import Decimal
import sys

# デコレーター:POST以外のリクエスト拒否かつCSPRトークンチェック無し
@csrf_exempt
@require_POST
def analyze_image(request):
    
    # DB保存用オブジェクト
    log_entry = AiAnalysisLog()

    # リクエストボディ解析
    try:
        # JSONファイルを辞書型に変換
        data = json.loads(request.body.decode('utf-8')) 
        image_path = data.get('imagePath')
        
        if not image_path:
            raise ValueError("Invalid or empty image path.")

        log_entry.image_path = image_path
    # VallueErrorは早々にレスポンスを返す
    except (json.JSONDecodeError, ValueError) as ex:
        log_entry.success = False
        log_entry.message = f"Error: Request parsing failed - {ex}"
        log_entry.request_timestamp = timezone.now()
        log_entry.response_timestamp = timezone.now()
        log_entry.save() 
        return JsonResponse({'success': False, 'message': log_entry.message}, status=400)


    try:
        # リクエスト送信時刻
        log_entry.request_timestamp = timezone.now()

        # API呼び出し 
        request_body = {'image_path': image_path}
        
        API_URL = "http://127.0.0.1:8000/api/aianalysis/mock/ai/analyze/"
        
        response = requests.post(API_URL, json=request_body, timeout=10) 
        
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

        # 完了
        return JsonResponse({
            'success': log_entry.success, 
            'message': log_entry.message,
            'class_id': log_entry.class_id,
            'confidence': log_entry.confidence
        }, status=200)

    except requests.exceptions.RequestException as ex:
        # 接続エラー、タイムアウトなど
        log_entry.success = False
        log_entry.message = f"Connection Error: {type(ex).__name__} - {ex}"
        
    except Exception as ex:
        # 予期せぬ致命的なエラー
        log_entry.success = False
        exc_tb = sys.exc_info()[2]
        log_entry.message = f"Fatal System Error: {ex.__class__.__name__} in file:{exc_tb.tb_lineno} - {ex}"
        
    # 接続エラーなどが起きた場合DBにログを保存
    if log_entry.response_timestamp is None:
        log_entry.response_timestamp = timezone.now()
        
    log_entry.save()
    
    # 500 Internal Server Errorを返す
    return JsonResponse({
        'success': False, 
        'message': 'An internal server error occurred.', 
        'detail': log_entry.message
    }, status=500)


    # ===============================
    # モックアップ
    # ===============================
@csrf_exempt
@require_POST
def mock_analyze(request):

    try:
        data = json.loads(request.body.decode('utf-8')) 
        image_path = data.get('image_path', '')
    except json.JSONDecodeError:
        image_path = ''

    # 失敗ケース レスポンス
    if "error" in image_path.lower():
        return JsonResponse({
            "success": False,
            "message": "Error:E50012",
            "estimated_data": None
        }, status=200)

    # 成功ケース
    if "success" in image_path.lower():
        class_id = 3
        confidence = 0.8683
    else:
        class_id = 4
        confidence = 0.8001

    # 成功レスポンス
    return JsonResponse({
        "success": True,
        "message": "success",
        "estimated_data": {
            "class": class_id,
            "confidence": confidence
        }
    }, status=200)