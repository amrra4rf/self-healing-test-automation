using SelfHealing.Domain.Enums;
namespace SelfHealing.Domain.Entities;

public class TestStep
{
    public Guid Id { get; set; } = Guid.NewGuid();
    public Guid AttemptId { get; set; }
    public int StepIndex { get; set; }
    public string Description { get; set; } = string.Empty;
    public string? Result { get; set; }
    public StepStatus? Status { get; set; }
    public string? ErrorMessage { get; set; }

    public TestRunAttempt Attempt { get; set; } = null!;
}