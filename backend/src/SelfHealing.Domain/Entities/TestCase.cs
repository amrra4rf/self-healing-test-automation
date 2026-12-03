namespace SelfHealing.Domain.Entities;

public class TestCase
{
    public Guid Id { get; set; } = Guid.NewGuid();
    public Guid ProjectId { get; set; }
    public string Name { get; set; } = string.Empty;
    public string Instructions { get; set; } = string.Empty;

    public string? StartUrl { get; set; }

    public Guid? CurrentScriptVersionId { get; set; }
    public DateTimeOffset CreatedAt { get; set; } = DateTimeOffset.UtcNow;
    public DateTimeOffset UpdatedAt { get; set; } = DateTimeOffset.UtcNow;

    public Project Project { get; set; } = null!;
    public List<ScriptVersion> ScriptVersions { get; set; } = new();
    public List<TestRun> Runs { get; set; } = new();
    public List<TestCaseSecret> Secrets { get; set; } = new();
}