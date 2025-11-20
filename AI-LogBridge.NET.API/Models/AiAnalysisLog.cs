using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

public class AiAnalysisLog
{
    // id int(11) NOT NULL AUTO_INCREMENT, PRIMARY KEY ('id')
    [Key]
    public int Id { get; set; }

    // image_path varchar(255) DEFAULT NULL
    public string ImagePath { get; set; }

    // success tinyint(1) NOT NULL
    public bool Success { get; set; }

    // message varchar(255) DEFAULT NULL
    public string Message { get; set; }

    // class int(11) DEFAULT NULL
    public int? Class { get; set; }

    // confidence decimal (5,4) DEFAULT NULL
    [Column(TypeName = "decimal(5,4)")]
    public decimal? Confidence { get; set; }

    // request_timestamp datetime (6) DEFAULT NULL
    public DateTime RequestTimestamp { get; set; }

    // response_timestamp datetime (6) DEFAULT NULL
    public DateTime ResponseTimestamp { get; set; }
}