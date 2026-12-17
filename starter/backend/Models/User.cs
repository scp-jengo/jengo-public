namespace JengoStarter.Api.Models;

public class User
{
    public int Id { get; set; }
    public string Subject { get; set; } = "";
    public string Name { get; set; } = "";
    public string Email { get; set; } = "";
    /// <summary>Comma-separated IAM roles, e.g. "admin,editor".</summary>
    public string IamRolesJson { get; set; } = "[]";
    public DateTime CreatedUtc { get; set; } = DateTime.UtcNow;
    public DateTime? LastLoginUtc { get; set; }
}
