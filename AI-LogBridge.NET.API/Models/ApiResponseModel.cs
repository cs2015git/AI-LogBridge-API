using System.Text.Json.Serialization;
public class ApiResponseModel
{
    [JsonPropertyName("success")]
    public bool Success { get; set; }

    [JsonPropertyName("message")]
    public string Message { get; set; }

    [JsonPropertyName("estimated_data")]
    public EstimatedDataModel? EstimatedData { get; set; }
}
