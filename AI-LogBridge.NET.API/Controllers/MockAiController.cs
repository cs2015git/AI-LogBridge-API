using Microsoft.AspNetCore.Mvc;

[ApiController]
[Route("mock/ai")]
public class MockAiController : ControllerBase
{
    // リクエストボディ定義
    public class MockRequest
    {
        public required string Image_Path { get; set; }
    }

    /// <summary>
    /// AI分析APIのモックアップエンドポイント。
    /// image_pathに特定のキーワードが含まれている場合に、失敗レスポンス返却
    /// </summary>
    [HttpPost("analyze")]
    public IActionResult AnalyzeMock([FromBody] MockRequest request)
    {

        // ----------------------------------------------------
        // 失敗ケース
        // ----------------------------------------------------
        if (request == null || string.IsNullOrEmpty(request.Image_Path))
        {
            return Ok(new
            {
                success = false,
                message = "Error:E00001 (Path missing)",
                estimated_data = (object)null
            });
        }

        // "error"含まれるパス名で「失敗」
        if (request.Image_Path.Contains("error"))
        {
            return Ok(new
            {
                success = false,
                message = "Error:E50012",
                estimated_data = (object)null
            });
        }

        // ----------------------------------------------------
        // 成功ケース
        // ----------------------------------------------------

        // "success"含まれるパス名で「クラス4」
        if (request.Image_Path.Contains("success"))
        {
            return Ok(new
            {
                success = true,
                message = "success",
                estimated_data = new
                {
                    @class = 4,
                    confidence = 0.9501
                }
            });
        }

        // それ以外のパスは「クラス3」の成功レスポンス返却
        return Ok(new
        {
            success = true,
            message = "success",
            estimated_data = new
            {
                @class = 3,
                confidence = 0.8683
            }
        });
    }
}