using Microsoft.EntityFrameworkCore;

public class AiAnalysisDbContext : DbContext
{
    public DbSet<AiAnalysisLog> AiAnalysisLogs { get; set; }

    public AiAnalysisDbContext(DbContextOptions<AiAnalysisDbContext> options)
        : base(options)
    {
    }

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<AiAnalysisLog>().ToTable("ai_analysis_log");

        modelBuilder.Entity<AiAnalysisLog>()
            .Property(l => l.Confidence)
            .HasColumnType("decimal(5,4)");
    }
}