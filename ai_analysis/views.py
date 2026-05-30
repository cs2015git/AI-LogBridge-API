from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import json

from . import services

# デコレーター:POST以外のリクエスト拒否かつCSRFトークンチェック無し
@csrf_exempt
@require_POST
def analyze_image(request):

    # リクエストボディ解析 + 入力検証 (HTTPの責務)
    try:
        data = json.loads(request.body.decode('utf-8'))
        image_path = data.get('imagePath')

        if not image_path:
            raise ValueError("Invalid or empty image path.")

    except (json.JSONDecodeError, ValueError) as ex:
        # 検証失敗ログの保存はサービス層に委譲
        message = services.save_invalid_request_log(ex)
        return JsonResponse({'success': False, 'message': message}, status=400)

    # オーケストレーション(API呼び出し・保存・例外処理)はサービス層へ委譲
    status_code, body = services.analyze_and_log(image_path)
    return JsonResponse(body, status=status_code)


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