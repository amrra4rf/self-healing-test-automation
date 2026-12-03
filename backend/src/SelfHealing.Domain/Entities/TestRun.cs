using SelfHealing.Domain.Enums;
namespace SelfHealing.Domain.Entities;

public class TestRun
{
    public Guid Id { get; set; } = Guid.NewGuid();
    public Guid TestCaseId { get; set; }
    public string StartedByUserId { get; set; } = string.Empty;
    public string InstructionsSnapshot { get; set; } = string.Empty;
    public RunStatus Status { get; set; } = RunStatus.Queued;
    public Outcome? Outcome { get; set; }
    public string? Reason { get; set; }
    public string? RawResponse { get; set; }          // jsonb
    public DateTimeOffset CreatedAt { get; set; } = DateTimeOffset.UtcNow;
    public DateTimeOffset? StartedAt { get; set; }
    public DateTimeOffset? FinishedAt { get; set; }
    //aa
    public bool HealingOccurred { get; set; } = false;

    public TestCase TestCase { get; set; } = null!;
    public List<TestRunAttempt> Attempts { get; set; } = new();
}