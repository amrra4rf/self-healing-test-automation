namespace SelfHealing.Domain.Entities;

public class TestCaseSecret
{
    public Guid Id { get; set; } = Guid.NewGuid();
    public Guid TestCaseId { get; set; }
    public string Name { get; set; } = string.Empty;
    public string ProtectedValue { get; set; } = string.Empty;

    public TestCase TestCase { get; set; } = null!;

}