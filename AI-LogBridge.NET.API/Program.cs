using Microsoft.AspNetCore.Builder;
using Microsoft.EntityFrameworkCore;
using Pomelo.EntityFrameworkCore.MySql.Infrastructure;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Hosting;

var builder = WebApplication.CreateBuilder(args);


// JSONデシリアライズ設定
builder.Services.AddControllers().AddJsonOptions(options =>
{
    // 外部APIのキー名が大文字小文字の混在やスネークケースでも対応できるように、
    // キー名の一致確認時に大文字小文字を区別しないように設定
    options.JsonSerializerOptions.PropertyNameCaseInsensitive = true;
});

builder.Services.AddHttpClient();


// DBアクセス層 (リポジトリ) 登録

// DbContextを DIコンテナに登録
builder.Services.AddDbContext<AiAnalysisDbContext>(options =>
    options.UseMySql(
        builder.Configuration.GetConnectionString("DefaultConnection"),
        new MySqlServerVersion(new Version(8, 0, 34))
    )
);

builder.Services.AddScoped<IDbRepository, DbRepository>();

builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();


var app = builder.Build();

// HTTPリクエストパイプライン
if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}

app.UseHttpsRedirection();

app.UseAuthorization();

app.MapControllers();

app.Run();