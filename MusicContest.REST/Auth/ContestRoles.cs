namespace MusicContest.REST.Auth;

public static class ContestRoles
{
    public const string Participant = "Participant";
    public const string Jury = "Jury";
    public const string Administrator = "Administrator";
    public const string All = Participant + "," + Jury + "," + Administrator;
    public const string Judges = Jury + "," + Administrator;
}
