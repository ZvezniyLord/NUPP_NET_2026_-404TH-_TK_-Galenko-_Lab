using Microsoft.AspNetCore.Identity;
using Microsoft.Extensions.Options;
using MusicContest.Infrastructure.Data;
using MusicContest.Infrastructure.Models;

namespace MusicContest.REST.Auth;

// Реєстрація через MapIdentityApi призначає тільки роль Participant.
public sealed class ContestUserManager(
    IUserStore<ContestUser> store,
    IOptions<IdentityOptions> optionsAccessor,
    IPasswordHasher<ContestUser> passwordHasher,
    IEnumerable<IUserValidator<ContestUser>> userValidators,
    IEnumerable<IPasswordValidator<ContestUser>> passwordValidators,
    ILookupNormalizer keyNormalizer,
    IdentityErrorDescriber errors,
    IServiceProvider services,
    ILogger<UserManager<ContestUser>> logger,
    MusicContestContext db)
    : UserManager<ContestUser>(store, optionsAccessor, passwordHasher, userValidators,
        passwordValidators, keyNormalizer, errors, services, logger)
{
    public override async Task<IdentityResult> CreateAsync(ContestUser user, string password)
    {
        await using var transaction = await db.Database.BeginTransactionAsync();
        var created = await base.CreateAsync(user, password);
        if (!created.Succeeded) return created;
        var assigned = await AddToRoleAsync(user, ContestRoles.Participant);
        if (!assigned.Succeeded) return assigned;
        await transaction.CommitAsync();
        return assigned;
    }
}
