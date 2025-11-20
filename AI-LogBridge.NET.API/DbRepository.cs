using System.Threading.Tasks;

public class DbRepository : IDbRepository
{
    private readonly AiAnalysisDbContext _context;

    public DbRepository(AiAnalysisDbContext context)
    {
        _context = context;
    }

    // IDbRepository SaveLogメソッドを EF Core実装に置換
    public async Task SaveLog(AiAnalysisLog logEntry)
    {
        // DBContext にログエントリ追加
        _context.AiAnalysisLogs.Add(logEntry);

        await _context.SaveChangesAsync();

        Console.WriteLine($"[DB] Log Saved successfully via EF Core. ID: {logEntry.Id}");
    }
}