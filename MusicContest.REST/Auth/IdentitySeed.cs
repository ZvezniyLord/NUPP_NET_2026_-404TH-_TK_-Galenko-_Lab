using Microsoft.AspNetCore.Identity;
using MusicContest.Infrastructure.Models;

namespace MusicContest.REST.Auth;

public static class IdentitySeed
{
    public static async Task InitializeAsync(IServiceProvider services, IConfiguration config)
    {
        var roles = services.GetRequiredService<RoleManager<IdentityRole>>();
        var users = services.GetRequiredService<UserManager<ContestUser>>();
        foreach (var role in new[] { ContestRoles.Participant, ContestRoles.Jury, ContestRoles.Administrator })
            if (!await roles.RoleExistsAsync(role))
                Ensure(await roles.CreateAsync(new IdentityRole(role)));

        // Привілейовані облікові записи створюються лише за конфігурацією оператора.
        foreach (var role in new[] { ContestRoles.Jury, ContestRoles.Administrator })
        {
            var email = config[$"IdentitySeed:{role}Email"];
            var password = config[$"IdentitySeed:{role}Password"];
            if (string.IsNullOrWhiteSpace(email) && string.IsNullOrWhiteSpace(password)) continue;
            if (string.IsNullOrWhiteSpace(email) || string.IsNullOrWhiteSpace(password))
                throw new InvalidOperationException($"Неповна конфігурація ролі {role}.");
            var user = await users.FindByEmailAsync(email);
            if (user is not null)
            {
                if (!await users.IsInRoleAsync(user, role))
                    throw new InvalidOperationException($"Обліковий запис для {role} вже зайнятий іншою роллю.");
                continue;
            }
            user = new ContestUser { UserName = email, Email = email, DisplayName = role };
            Ensure(await users.CreateAsync(user, password));
            Ensure(await users.AddToRoleAsync(user, role));
            Ensure(await users.RemoveFromRoleAsync(user, ContestRoles.Participant));
        }
    }

    private static void Ensure(IdentityResult result)
    {
        if (!result.Succeeded)
            throw new InvalidOperationException(string.Join("; ", result.Errors.Select(e => e.Code)));
    }
}
