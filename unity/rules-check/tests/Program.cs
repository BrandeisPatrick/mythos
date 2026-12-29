// Runs the rule tests without Unity.
static class Program
{
    static int Main(string[] args) => new NUnitLite.AutoRun(typeof(Program).Assembly).Execute(args);
}
