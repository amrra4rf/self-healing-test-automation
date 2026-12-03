using SelfHealing.Domain.Enums;
namespace SelfHealing.Domain.Entities;

public class ScriptVersion
{
    public Guid Id { get; set; } = Guid.NewGuid();
    public Guid TestCaseId { get; set; }
    public int VersionNumber { get; set; }
    public string ScriptText { get; set; } = string.Empty;
    public ScriptSource Source { get; set; }
    public string? ModelName { get; set; }
    public DateTimeOffset CreatedAt { get; set; } = DateTimeOffset.UtcNow;

    public TestCase TestCase { get; set; } = null!;
    //added
    public string GeneratedFromInstructions { get; set; } = string.Empty;

}