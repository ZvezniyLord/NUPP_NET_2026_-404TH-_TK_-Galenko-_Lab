using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Infrastructure;
using Microsoft.EntityFrameworkCore.Migrations;
using MusicContest.Infrastructure.Data;
using MusicContest.Infrastructure.Models;
using Xunit;

namespace MusicContest.Common.Tests;

public class Lab5MigrationTests
{
    [Fact]
    public async Task IdentityMigrationPreservesExistingContestData()
    {
        await using var connection = new SqliteConnection("Data Source=:memory:");
        await connection.OpenAsync();
        var options = new DbContextOptionsBuilder<MusicContestContext>().UseSqlite(connection).Options;
        await using var db = new MusicContestContext(options);
        await db.GetService<IMigrator>().MigrateAsync("20261121130000_InitialCreate");
        db.Songs.Add(new SongModel { Title = "Щедрик", OriginalArtist = "Микола Леонтович" });
        await db.SaveChangesAsync();

        await db.Database.MigrateAsync();
        Assert.Equal("Щедрик", (await db.Songs.SingleAsync()).Title);
        var tables = await db.Database.SqlQueryRaw<string>(
            "SELECT name AS Value FROM sqlite_master WHERE type='table'").ToListAsync();
        foreach (var table in new[] { "AspNetUsers", "AspNetRoles", "AspNetUserRoles",
            "AspNetUserClaims", "AspNetRoleClaims", "AspNetUserLogins", "AspNetUserTokens" })
            Assert.Contains(table, tables);
        Assert.Empty(await db.Users.ToListAsync());
    }
}
