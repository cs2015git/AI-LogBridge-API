from django.test import TestCase
# URL名を基に実際のパスを生成する関数
from django.urls import reverse
from django.utils import timezone
from decimal import Decimal

import requests
from .models import AiAnalysisLog
# 外部API通信をモック化するためのライブラリ 
from unittest.mock import patch, Mock 
import json
from decimal import Decimal


# ==============================
# モデルテスト(DB操作検証)
# ==============================
class AiAnalysisLogModelTest(TestCase):
    
    # データ作成 
    def setUp(self):
        
        # 成功ケースのログデータ作成
        self.log_success = AiAnalysisLog.objects.create(
            image_path='/test/images/sample_ok.jpg',
            success=True,
            message='Success',
            class_id=5, 
            confidence=Decimal('0.9876'),
            request_timestamp=timezone.now(),
            response_timestamp=timezone.now()
        )
        
        # 失敗ケースのログデータ作成
        self.log_failure = AiAnalysisLog.objects.create(
            image_path='/test/images/sample_ng.jpg',
            success=False,
            message='Error: MODEL_FAILURE',
            class_id=None, 
            confidence=None,
            request_timestamp=timezone.now(),
            response_timestamp=timezone.now()
        )
        
    # テストメソッド

    def test_success_log_values(self):

        log = self.log_success
        
        # DBにオブジェクトがあるか確認
        self.assertIsInstance(log, AiAnalysisLog)
        
        # 値の検証
        self.assertTrue(log.success)
        self.assertEqual(log.message, 'Success')
        self.assertEqual(log.class_id, 5) 
        self.assertEqual(log.image_path, '/test/images/sample_ok.jpg')
        self.assertEqual(self.log_success.confidence, Decimal('0.9876'))
        
    def test_failure_log_values(self):
        log = self.log_failure

        # 値の検証        
        self.assertFalse(log.success)
        self.assertEqual(log.message, 'Error: MODEL_FAILURE')
        self.assertIsNone(log.class_id)
        self.assertIsNone(log.confidence)


    def test_str_returns_expected_format(self):

        # models.pyの__str__メソッドの検証
        log_id = self.log_success.id
        expected_str = f"Log ID: {log_id} | Path: {self.log_success.image_path}"
        
        self.assertEqual(str(self.log_success), expected_str)


# ==============================
# APIの統合テスト(View関数検証)
# ==============================
class AiAnalysisViewTest(TestCase):
    
    # テスト用のJSONリクエストボディを準備
    def setUp(self):
        self.success_data = {'imagePath': '/image/d03f1d36ca69348c51aa/test_ok.jpg'}
        self.failure_data = {'imagePath': '/image/d03f1d36ca69348c51aa/test_error.jpg'}
        self.invalid_data = {}
        
        # APIエンドポイントのURL
        # URLに付けた名前（name属性）を使い、対応する完全なURLパスを動的に生成
        self.url = reverse('analyze_image')
        

    # requests.postをmock_postに置き換えるデコレーター
    @patch('requests.post')
    def test_01_api_success_and_db_save(self, mock_post):
        """
        [正常系] モックAPIが成功を返し、DBに正しく保存されることをテストする
        """
        # モック応答設定
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.ok = True
        
        # モックView関数が返すはずの構造を定義
        mock_response.json.return_value = {
            "success": True,
            "message": "success",
            "estimated_data": {
                "class": 4,
                "confidence": 0.9501
            }
        }
        
        # requests.post が呼び出されたら、上記のモック応答を返すように設定
        mock_post.return_value = mock_response
                
        # リクエスト
        response = self.client.post(
            self.url,
            data=json.dumps(self.success_data),
            content_type='application/json'
        )
        
        # 検証
        
        # HTTPレスポンス
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['success'], True)
        
        # DB：ログが1件保存されているか
        self.assertEqual(AiAnalysisLog.objects.count(), 1)
        log = AiAnalysisLog.objects.first()
        
        # DBに保存された値がモックからの応答と一致するか
        self.assertEqual(log.class_id, 4)
        self.assertEqual(log.image_path, self.success_data['imagePath'])
        self.assertEqual(log.confidence, Decimal('0.9501'))
        
        
    @patch('requests.post')
    def test_02_api_failure_and_db_save(self, mock_post):
        """
        [失敗系] モックAPIが失敗フラグを返し、エラーメッセージがDBに保存されることをテストする
        """
        # モック応答設定
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.ok = True
        
        mock_response.json.return_value = {
            "success": False,
            "message": "Error:E50012",
            "estimated_data": None
        }
        mock_post.return_value = mock_response
        
        # リクエスト
        response = self.client.post(
            self.url,
            data=json.dumps(self.failure_data),
            content_type='application/json'
        )
        
        # 検証
        
        # HTTPレスポンス
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['success'], False)
        
        # DB
        self.assertEqual(AiAnalysisLog.objects.count(), 1)
        log = AiAnalysisLog.objects.first()
        
        # エラーメッセージが正しく保存されているか
        self.assertFalse(log.success)
        self.assertEqual(log.message, "Error:E50012")
        self.assertIsNone(log.class_id)
        
        
    @patch('requests.post', side_effect=requests.exceptions.RequestException("Timeout"))
    def test_03_connection_error_handling(self, mock_post):
        """
        [例外系] ネットワーク接続エラー発生で500を返し、エラーログが保存されることをテストする
        """
        # モック応答設定
        # side_effect使用でrequests.postがRequestExceptionを発生させる
        
        # リクエスト
        response = self.client.post(
            self.url,
            data=json.dumps(self.success_data),
            content_type='application/json'
        )
        
        # 検証
        
        # HTTPレスポンス
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json()['success'], False)
        
        # DB
        self.assertEqual(AiAnalysisLog.objects.count(), 1)
        log = AiAnalysisLog.objects.first()
        
        # ログメッセージにエラー詳細が含まれているか
        self.assertIn("Connection Error", log.message)
        self.assertFalse(log.success)
        
        
    def test_04_invalid_input_handling(self):
        """
        [バリデーション失敗] imagePathが空のなら400を返し、ログが保存されることをテストする
        """
        # リクエスト　imagePathを空で送信
        response = self.client.post(
            self.url,
            data=json.dumps(self.invalid_data),
            content_type='application/json'
        )
        
        # 検証
        
        # HTTPレスポンス
        self.assertEqual(response.status_code, 400)
        
        # DB
        self.assertEqual(AiAnalysisLog.objects.count(), 1)
        log = AiAnalysisLog.objects.first()
        
        # ログメッセージにバリデーションエラーが含まれていることを確認
        self.assertIn("Invalid or empty image path", log.message)
        self.assertFalse(log.success)
        
        
    @patch('requests.post')
    def test_05_invalid_json_response_handling(self, mock_post):
        """
        [例外系] 外部APIが有効なHTTPステータス (200) を返したが、ボディが不正なJSONの場合
        500を返し、エラーログが保存されることをテストする (JSONDecodeError)
        """
        # モック応答設定 (不正なHTML/テキストを返すシミュレーション)
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.ok = True
        
        # .json() メソッドが JSONDecodeError を発生させるように設定
        mock_response.json.side_effect = json.JSONDecodeError("Expecting value", "<html>", 0)
        mock_post.return_value = mock_response

        # リクエスト
        response = self.client.post(
            self.url,
            data=json.dumps(self.success_data),
            content_type='application/json'
        )
        
        # 検証
        
        # HTTPレスポンス
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json()['success'], False)

        # DB
        self.assertEqual(AiAnalysisLog.objects.count(), 1)
        log = AiAnalysisLog.objects.first()
        
        # ログメッセージに JSONDecodeError に関する情報が含まれているか
        self.assertIn("JSONDecodeError", log.message)
        self.assertFalse(log.success)

        # 成功の時に記録されるフィールドがNULLであるか
        self.assertIsNone(log.class_id)
        self.assertIsNone(log.confidence)