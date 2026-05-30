# 📄 README: AI-LogBridge API (Django / Python)

> **このリポジトリは Python (Django) 実装です。**
> C# (ASP.NET Core) 実装は別リポジトリ
> [AI-LogBridge-NET-API](https://github.com/cs2015git/AI-LogBridge-NET-API) に独立しています。
> 両者は同一設計・同一の MySQL スキーマ (`ai_analysis_log`) を共有します。
>
> *This repository is the Python (Django) implementation. The C# (ASP.NET Core)
> implementation lives in a separate repository:
> [AI-LogBridge-NET-API](https://github.com/cs2015git/AI-LogBridge-NET-API).
> Both share the same design and the same MySQL schema (`ai_analysis_log`).*

## I. 概要とプロジェクトの目的 (Project Overview and Goals)

### プロジェクト名: AI-LogBridge API (二言語実装)

[日本語]

このプロジェクトは、**外部AI分析サービスの結果をキャプチャし、永続的に保存・管理するための堅牢なバックエンドサービス**です。データの永続化、非同期通信、および高度なエラーログ管理に特化しています。

  * **API連携の管理**: 外部サービスAPIからのレスポンスを代理で処理し、データの品質と完全性を保証します。
  * **多言語実装**: 同じ設計（リポジトリパターン/ORM）に基づき、**Python (Django)** と **C\# (ASP.NET Core)** の二つの主要な技術スタックで実装することで、技術適応能力と設計の一貫性を証明します。
  * **データ永続化**: 提供されたMySQLスキーマに基づき、分析結果を正確に記録・管理します。

-----

[English]

### Project Name: AI-LogBridge API (Dual-Language Backend)

This project is a **robust backend service designed to capture, persistently store, and manage the results from an external AI analysis service**. It specializes in data persistence, asynchronous communication, and advanced error logging.

  * **API Integration Management**: It acts as a proxy to process responses from the external service API, ensuring data quality and integrity.
  * **Dual-Language Implementation**: Based on the same architecture (Repository Pattern/ORM), the system is implemented using two major technology stacks: **Python (Django)** and **C\# (ASP.NET Core)**, demonstrating technical adaptability and design consistency.
  * **Data Persistence**: Analysis results are accurately recorded and managed according to the provided MySQL schema.

-----

## II. 採用技術スタックとアーキテクチャ (Adopted Technology Stack and Architecture)

| 要素 (Element) | Python版 (Django) | C\#版 (ASP.NET Core) | 永続化層 (Persistence Layer) |
| :--- | :--- | :--- | :--- |
| **フレームワーク (Framework)** | Django 4.x | ASP.NET Core Web API | - |
| **ORM/データ (ORM/Data)** | Django ORM | Entity Framework Core (EF Core) | - |
| **外部通信 (External Comm.)** | `requests` ライブラリ (`requests` library) | `HttpClient` | - |
| **設計原則 (Design Principles)** | MTVモデル (MTV Model)、View Function | Controller、DI (Dependency Injection)、リポジトリパターン (Repository Pattern) | MySQL 8.0 (Docker) |

### ログと堅牢性の設計 (Logging and Robustness Design)

  * **時刻管理 (Time Management)**: `request_timestamp` と `response_timestamp` を記録するロギングシステムを実装し、APIの\*\*レイテンシ（遅延時間）\*\*計測に対応しています (Implemented logging system to record both timestamps, supporting **API latency** measurement)。
  * **エラー耐性 (Error Tolerance)**: ネットワーク接続エラー、外部APIからの不正なJSON応答など、**全ての異常系シナリオ**を捕捉し、サーバーのクラッシュを防ぎつつ、エラー詳細をデータベースに記録します (Captures **all abnormal scenarios**, preventing server crashes and recording detailed error information in the database)。

-----

## III. 環境構築と実行手順 (Setup and Execution Procedures)

### A. データベースの起動 (Database Setup - Docker)

MySQLサーバーコンテナが稼働していることを確認してください (Ensure the MySQL server container is running)。

```bash
# Dockerコンテナが停止している場合、これで起動 (Start the Docker container if it is stopped)
docker start mysql-ai-log 
```

### B. Python/Django Backendのセットアップ (Python/Django Backend Setup)

プロジェクトのルートディレクトリで実行します (Execute commands from the project root directory)。

```bash
# 1. 仮想環境の有効化 (Activate the Virtual Environment)
# macOS/Linux (Bash)
source venv/bin/activate
# Windows (Command Prompt / PowerShell)
.\venv\Scripts\activate

# 2. 依存関係のインストール (Install Dependencies - OS共通)
pip install -r requirements.txt

# 3. サーバーの起動 (Start the Server - OS共通)
python manage.py runserver
```

サーバーは **`http://127.0.0.1:8000/`** で起動します (The server will start at this address)。

### C. 動作確認 (Functional Verification - Postman / API Endpoints)

以下のURLに対して **`POST`** リクエストを送信し、動作を確認します (Send a **`POST`** request to the following URL to confirm operation)。

| テストシナリオ (Scenario) | URL (Django) | リクエストボディ (Request Body - JSON) | 期待される結果 (Expected Result) |
| :--- | :--- | :--- | :--- |
| **正常系 (Success)** | `/api/aianalysis/analyze/` | `{"imagePath": "/image/success.jpg"}` | **200 OK**。DBに成功ログと分析結果を保存 (Saves success log and analysis result to DB)。 |
| **失敗系 (Failure - API Mock)** | `/api/aianalysis/analyze/` | `{"imagePath": "/image/error.jpg"}` | **200 OK**。DBにエラーコード（`E50012`）と失敗フラグを保存 (Saves error code and failure flag to DB)。 |
| **バリデーション失敗 (Validation)** | `/api/aianalysis/analyze/` | `{}` (imagePath 無し) | **400 Bad Request**。DBに検証エラーログを保存 (Saves a validation-error log to DB)。 |

> 接続エラーや外部APIの不正JSON応答 (`JSONDecodeError`) で **500** を返す異常系ロジックは、
> ユニットテスト (`test_03`, `test_05`) で完全に検証しています。モックエンドポイントは常に正しいJSONを返すため、
> これらの500系はテストでのみ再現します
> (The 500 error-handling paths for connection errors and invalid JSON responses are
> fully verified by unit tests; the live mock always returns valid JSON.)

-----

## IV. コード品質の保証 (Code Quality Assurance)

[日本語]

プロジェクトの信頼性を保証するため、すべてのコアロジックに対してユニットテストを実装しています。

  * **テストの実行コマンド**: `python manage.py test ai_analysis`
  * **結果**: **全8件のテストが合格**しました。
  * **カバー範囲**: モデルのデータ型の正確性、View関数内のモック通信、DBへの保存、ネットワークエラーおよび**不正なJSON応答**（JSONDecodeError）時のロジックを**完全に検証**しています。

このテスト保証は、本プロジェクトがプロフェッショナルな品質基準で開発されていることを示します。

-----

[English]

Unit tests have been implemented for all core logic to ensure project reliability.

  * **Test Execution Command**: `python manage.py test ai_analysis`
  * **Result**: **All 8 tests passed successfully.**
  * **Coverage**: Coverage includes validation of model data types, mock communication in View functions, DB persistence, network errors, and **fully verified logic** for handling **invalid JSON responses** (`JSONDecodeError`).

This test assurance demonstrates that the project was developed to professional quality standards.