using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SelfHealing.Domain.Entities;
using SelfHealing.Infrastructure.Identity;

namespace SelfHealing.Infrastructure.Persistence.Configurations;

public class ProjectConfiguration : IEntityTypeConfiguration<Project>
{
    public void Configure(EntityTypeBuilder<Project> b)
    {
        b.HasIndex(x => x.OwnerId);
        b.HasOne<ApplicationUser>().WithMany()
            .HasForeignKey(x => x.OwnerId)
            .OnDelete(DeleteBehavior.Cascade);
    }
}

public class TestCaseConfiguration : IEntityTypeConfiguration<TestCase>
{
    public void Configure(EntityTypeBuilder<TestCase> b)
    {
        b.HasIndex(x => x.ProjectId);
        b.HasOne(x => x.Project).WithMany(p => p.TestCases)
            .HasForeignKey(x => x.ProjectId)
            .OnDelete(DeleteBehavior.Cascade);

        // The current script must belong to the SAME test case:
        // composite FK (CurrentScriptVersionId, Id) -> ScriptVersions (Id, TestCaseId).
        // No navigation property on purpose: always set the scalar CurrentScriptVersionId.
        b.HasOne<ScriptVersion>().WithMany()
            .HasForeignKey(x => new { x.CurrentScriptVersionId, x.Id })
            .HasPrincipalKey(v => new { v.Id, v.TestCaseId })
            .IsRequired(false)
            .OnDelete(DeleteBehavior.NoAction);
    }
}

public class TestCaseSecretConfiguration : IEntityTypeConfiguration<TestCaseSecret>
{
    public void Configure(EntityTypeBuilder<TestCaseSecret> b)
    {
        b.HasIndex(x => new { x.TestCaseId, x.Name }).IsUnique();
        b.HasOne(x => x.TestCase).WithMany(t => t.Secrets)
            .HasForeignKey(x => x.TestCaseId)
            .OnDelete(DeleteBehavior.Cascade);
    }
}

public class ScriptVersionConfiguration : IEntityTypeConfiguration<ScriptVersion>
{
    public void Configure(EntityTypeBuilder<ScriptVersion> b)
    {
        b.Property(x => x.Source).HasConversion<string>();
        b.HasAlternateKey(x => new { x.Id, x.TestCaseId });
        b.HasIndex(x => new { x.TestCaseId, x.VersionNumber }).IsUnique();
        b.HasOne(x => x.TestCase).WithMany(t => t.ScriptVersions)
            .HasForeignKey(x => x.TestCaseId)
            .OnDelete(DeleteBehavior.Cascade);
    }
}

public class TestRunConfiguration : IEntityTypeConfiguration<TestRun>
{
    public void Configure(EntityTypeBuilder<TestRun> b)
    {
        b.Property(x => x.Status).HasConversion<string>();
        b.Property(x => x.Outcome).HasConversion<string>();
        b.Property(x => x.RawResponse).HasColumnType("jsonb");
        b.HasIndex(x => new { x.TestCaseId, x.CreatedAt });
        b.HasIndex(x => x.StartedByUserId);
        b.HasOne(x => x.TestCase).WithMany(t => t.Runs)
            .HasForeignKey(x => x.TestCaseId)
            .OnDelete(DeleteBehavior.Cascade);
        b.HasOne<ApplicationUser>().WithMany()
            .HasForeignKey(x => x.StartedByUserId)
            .OnDelete(DeleteBehavior.Restrict);
        //===================================//
        b.HasAlternateKey(x => new { x.Id, x.TestCaseId });
    }
}

public class TestRunAttemptConfiguration : IEntityTypeConfiguration<TestRunAttempt>
{
    public void Configure(EntityTypeBuilder<TestRunAttempt> b)
    {
        b.Property(x => x.Status).HasConversion<string>();
        b.Property(x => x.Outcome).HasConversion<string>();
        b.Property(x => x.ResultJson).HasColumnType("jsonb");
        b.HasIndex(x => new { x.TestRunId, x.AttemptNumber }).IsUnique();
        b.HasIndex(x => x.ScriptVersionId);
        b.HasOne(x => x.TestRun).WithMany(r => r.Attempts)
           .HasForeignKey(x => new { x.TestRunId, x.TestCaseId })
           .HasPrincipalKey(r => new { r.Id, r.TestCaseId })
            // .HasForeignKey(x => x.TestRunId)
            .OnDelete(DeleteBehavior.Cascade);
        b.HasOne(x => x.ScriptVersion).WithMany()
            .HasForeignKey(x => new { x.ScriptVersionId, x.TestCaseId })
            .HasPrincipalKey(v => new { v.Id, v.TestCaseId })
            //   .HasForeignKey(x => x.ScriptVersionId)
            .OnDelete(DeleteBehavior.NoAction);
    }
}

public class TestStepConfiguration : IEntityTypeConfiguration<TestStep>
{
    public void Configure(EntityTypeBuilder<TestStep> b)
    {
        b.Property(x => x.Status).HasConversion<string>();
        b.HasIndex(x => new { x.AttemptId, x.StepIndex }).IsUnique();
        b.HasOne(x => x.Attempt).WithMany(a => a.Steps)
            .HasForeignKey(x => x.AttemptId)
            .OnDelete(DeleteBehavior.Cascade);
    }
}