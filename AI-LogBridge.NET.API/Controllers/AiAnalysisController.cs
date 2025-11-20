using Microsoft.AspNetCore.Mvc;
using System.Net.Http;
using System.Threading.Tasks;
using System;
using System.Net.Http.Json;
using System.Text.Json;
using System.ComponentModel.DataAnnotations;
using System.Text.Json.Serialization;

[ApiController]
[Route("api/[controller]")]
public class AiAnalysisController : ControllerBase
{
    private readonly HttpClient _httpClient;
    private readonly IDbRepository _dbRepository;

    public AiAnalysisController(HttpClient httpClient, IDbRepository dbRepository)
    {
        _httpClient = httpClient;
        _dbRepository = dbRepository;
    }

    /// <summary>
    /// 画像パスを受け取り、分析APIを呼び出し結果をDBに保存する。
    /// </summary>
    [HttpPost("analyze")]
    public async Task<IActionResult> AnalyzeImage([FromBody] AnalyzeRequestDto request)
    {
        var logEntry = new AiAnalysisLog { ImagePath = request.ImagePath };
        // imagePathが空の場合などはメソッド実行されず、400 Bad Request

        try
        {
            // リクエスト送信時刻
            logEntry.RequestTimestamp = DateTime.UtcNow;

            // リクエストボディ
            var requestBody = new { image_path = request.ImagePath };

            // API呼び出し
            var response = await _httpClient.PostAsJsonAsync("http://localhost:5048/mock/ai/analyze", requestBody);

            // レスポンス受信時刻
            logEntry.ResponseTimestamp = DateTime.UtcNow;

            // HTTPステータスコードをチェック
            if (!response.IsSuccessStatusCode)
            {
                // 接続はできたが、API側でエラー発生
                logEntry.Success = false;
                // エラーレスポンスの内容保存
                logEntry.Message = $"HTTP Error: {response.StatusCode} - {await response.Content.ReadAsStringAsync()}";

                await _dbRepository.SaveLog(logEntry);
                return StatusCode((int)response.StatusCode, new { success = false, message = logEntry.Message });
            }

            // JSONレスポンス解析
            var apiResponse = await response.Content.ReadFromJsonAsync<ApiResponseModel>();

            if (apiResponse == null)
            {
                // JSONが空またはデシリアライズ失敗
                logEntry.Success = false;
                logEntry.Message = "Error: API returned empty or invalid JSON response.";
            }
            else if (apiResponse.Success)
            {
                // 成功時
                logEntry.Success = true;
                logEntry.Message = apiResponse.Message;

                if (apiResponse.EstimatedData != null)
                {
                    logEntry.Class = apiResponse.EstimatedData.Class;
                    logEntry.Confidence = apiResponse.EstimatedData.Confidence;
                }
            }
            else
            {
                // 失敗時
                logEntry.Success = false;
                logEntry.Message = apiResponse.Message;
            }

            await _dbRepository.SaveLog(logEntry);

            return Ok(new
            {
                success = logEntry.Success,
                message = logEntry.Message,

                // 成功時のみ値が入る可能性のあるデータを返す
                class_id = logEntry.Class,
                confidence = logEntry.Confidence
            });
        }
        catch (HttpRequestException ex)
        {
            // 接続エラー、タイムアウトなど
            logEntry.Success = false;
            logEntry.Message = $"Connection Error (HttpClient): {ex.Message}";
        }
        catch (JsonException ex)
        {
            // JSONの形式が不正
            logEntry.Success = false;
            logEntry.Message = $"JSON Parsing Error: {ex.Message}";
        }
        catch (Exception ex)
        {
            // その他の致命的なエラー
            logEntry.Success = false;
            logEntry.Message = $"Fatal System Error: {ex.Message}";
        }

        // 接続エラーなどで response_timestampが取得できなかった場合は現在時刻で上書き
        if (logEntry.ResponseTimestamp == default)
        {
            logEntry.ResponseTimestamp = DateTime.UtcNow;
        }

        // エラーログ保存
        await _dbRepository.SaveLog(logEntry);

        // クライアントにサーバーエラー返却
        return StatusCode(500, new
        {
            success = false,
            message = "An internal server error occurred.",
            detail = logEntry.Message 
        });
    }
}