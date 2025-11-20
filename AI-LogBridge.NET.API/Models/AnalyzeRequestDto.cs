using System.ComponentModel.DataAnnotations;

public class AnalyzeRequestDto
{
    [Required(ErrorMessage = "imagePathは必須フィールドです。")]
    public required string ImagePath { get; set; }
}
