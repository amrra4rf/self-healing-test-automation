using Microsoft.AspNetCore.Identity.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore;
using SelfHealing.Domain.Entities;
using SelfHealing.Infrastructure.Identity;

namespace SelfHealing.Infrastructure.Persistence;

public class AppDbContext : IdentityDbContext<ApplicationUser>
{
    public AppDbContext(DbContextOptions<AppDbContext> options) : base(options) { }

    public DbSet<Project> Projects => Set<Project>();
    public DbSet<TestCase> TestCases => Set<TestCase>();
    public DbSet<TestCaseSecret> TestCaseSecrets => Set<TestCaseSecret>();
    public DbSet<ScriptVersion> ScriptVersions => Set<ScriptVersion>();
    public DbSet<TestRun> TestRuns => Set<TestRun>();
    public DbSet<TestRunAttempt> TestRunAttempts => Set<TestRunAttempt>();
    public DbSet<TestStep> TestSteps => Set<TestStep>();

    protected override void OnModelCreating(ModelBuilder builder)
    {
        base.OnModelCreating(builder);
        builder.ApplyConfigurationsFromAssembly(typeof(AppDbContext).Assembly);
    }
}