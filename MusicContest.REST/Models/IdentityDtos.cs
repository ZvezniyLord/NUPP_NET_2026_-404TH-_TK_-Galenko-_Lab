using System.ComponentModel.DataAnnotations;

namespace MusicContest.REST.Models;

public sealed class PerformanceSubmission
{
    [Required, StringLength(150, MinimumLength = 1)]
    public string StageName { get; init; } = "";
    [Range(1, int.MaxValue)]
    public int SongDatabaseId { get; init; }
}

public sealed class PerformanceScore
{
    [Range(0, 100)]
    public double Score { get; init; }
    public bool IsCompleted { get; init; }
}
