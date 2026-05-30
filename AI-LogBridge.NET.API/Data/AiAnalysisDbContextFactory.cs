using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Design;
using Pomelo.EntityFrameworkCore.MySql.Infrastructure;
using Microsoft.Extensions.Configuration;

public class AiAnalysisDbContextFactory : IDesignTimeDbContextFactory<AiAnalysisDbContext>
{
    // dotnet efツール実行時に呼び出し
    public AiAnalysisDbContext CreateDbContext(string[] args)
    {
        // appsettings.json読み込み（接続文字列のパスワード等は環境変数で上書き）
        IConfigurationRoot configuration = new ConfigurationBuilder()
            .SetBasePath(Directory.GetCurrentDirectory())
            .AddJsonFile("appsettings.json", optional: true)
            .AddEnvironmentVariables()
            .Build();

        var connectionString = configuration.GetConnectionString("DefaultConnection");

        var builder = new DbContextOptionsBuilder<AiAnalysisDbContext>();

        builder.UseMySql(
                connectionString,
                new MySqlServerVersion(new Version(8, 0, 34))
            );

        return new AiAnalysisDbContext(builder.Options);
    }
}