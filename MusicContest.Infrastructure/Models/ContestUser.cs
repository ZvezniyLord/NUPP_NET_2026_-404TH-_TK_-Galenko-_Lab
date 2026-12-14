using Microsoft.AspNetCore.Identity;

namespace MusicContest.Infrastructure.Models;

public sealed class ContestUser : IdentityUser
{
    public string DisplayName { get; set; } = "";
    public int? ParticipantDatabaseId { get; set; }
    public ContestParticipantModel? ContestParticipant { get; set; }
}
