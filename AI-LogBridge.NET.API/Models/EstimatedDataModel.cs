using System.Text.Json.Serialization;

public class EstimatedDataModel
{
    [JsonPropertyName("class")]
    public int Class { get; set; }

    [JsonPropertyName("confidence")]
    public decimal Confidence { get; set; }
}