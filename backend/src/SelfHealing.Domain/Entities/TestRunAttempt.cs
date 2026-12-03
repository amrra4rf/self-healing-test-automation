using SelfHealing.Domain.Enums;
namespace SelfHealing.Domain.Entities;

public class TestRunAttempt
{
    public Guid Id { get; set; } = Guid.NewGuid();
    public Guid TestRunId { get; set; }
    public int AttemptNumber { get; set; }
    public Guid ScriptVersionId { get; set; }
    public RunStatus Status { get; set; } = RunStatus.Queued;
    public Outcome? Outcome { get; set; }
    public string? ResultUrl { get; set; }
    public string? PageTitle { get; set; }
    public string? ResultMessage { get; set; }
    public string? ResultJson { get; set; }           // jsonb: full runner result
    public string? ErrorType { get; set; }
    public string? ErrorMessage { get; set; }
    public int? FailedLineNumber { get; set; }
    public string? FailedLine { get; set; }
    public string? ScreenshotPath { get; set; }
    public DateTimeOffset CreatedAt { get; set; } = DateTimeOffset.UtcNow;
    public DateTimeOffset? StartedAt { get; set; }
    public DateTimeOffset? FinishedAt { get; set; }

    public TestRun TestRun { get; set; } = null!;
    public ScriptVersion ScriptVersion { get; set; } = null!;
    public List<TestStep> Steps { get; set; } = new();
    //---
    public Guid TestCaseId { get; set; }
}