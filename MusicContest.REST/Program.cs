using Microsoft.AspNetCore.Identity;
using Microsoft.EntityFrameworkCore;
using Microsoft.OpenApi.Models;
using MusicContest.Common.Services;
using MusicContest.Infrastructure.Data;
using MusicContest.Infrastructure.Models;
using MusicContest.Infrastructure.Repositories;
using MusicContest.Infrastructure.Services;
using MusicContest.REST.Auth;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen(options =>
{
    options.AddSecurityDefinition("Bearer", new OpenApiSecurityScheme
    {
        Type = SecuritySchemeType.Http, Scheme = "bearer",
        Description = "Вставте accessToken, отриманий через POST /login."
    });
    options.AddSecurityRequirement(new OpenApiSecurityRequirement
    {
        [new OpenApiSecurityScheme
        {
            Reference = new OpenApiReference { Type = ReferenceType.SecurityScheme, Id = "Bearer" }
        }] = Array.Empty<string>()
    });
});

builder.Services.AddDbContext<MusicContestContext>(options =>
    options.UseSqlite($"Data Source={MusicContestDatabase.PathToDatabase()}"));
builder.Services.AddIdentityApiEndpoints<ContestUser>(options =>
{
    options.User.RequireUniqueEmail = true;
    options.Password.RequiredLength = 10;
})
    .AddRoles<IdentityRole>()
    .AddEntityFrameworkStores<MusicContestContext>()
    .AddUserManager<ContestUserManager>();
builder.Services.AddAuthentication(options =>
{
    options.DefaultAuthenticateScheme = IdentityConstants.BearerScheme;
    options.DefaultChallengeScheme = IdentityConstants.BearerScheme;
    options.DefaultForbidScheme = IdentityConstants.BearerScheme;
});
builder.Services.AddAuthorization();

builder.Services.AddScoped<IRepository<SongModel>, EfRepository<SongModel>>();
builder.Services.AddScoped<IRepository<PerformanceModel>, EfRepository<PerformanceModel>>();
builder.Services.AddScoped<ICrudServiceAsync<SongModel>, RepositoryCrudServiceAsync<SongModel>>();
builder.Services.AddScoped<ICrudServiceAsync<PerformanceModel>, RepositoryCrudServiceAsync<PerformanceModel>>();

var app = builder.Build();
app.UseSwagger();
app.UseSwaggerUI();
app.UseAuthentication();
app.UseAuthorization();
app.MapIdentityApi<ContestUser>();
app.MapControllers();

await using (var scope = app.Services.CreateAsyncScope())
{
    var db = scope.ServiceProvider.GetRequiredService<MusicContestContext>();
    await db.Database.MigrateAsync();
    await IdentitySeed.InitializeAsync(scope.ServiceProvider, app.Configuration);
}
app.Run();

public partial class Program { }
