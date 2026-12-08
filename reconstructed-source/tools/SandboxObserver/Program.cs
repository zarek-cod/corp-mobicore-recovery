using System.ComponentModel;
using System.Diagnostics;
using System.Net;
using System.Net.Sockets;
using System.Runtime.InteropServices;
using System.Security.Principal;
using System.Text;
using System.Text.Json;

internal static class Program
{
    private const uint CreateSuspended = 0x4;
    private const uint ExtendedStartupInfo = 0x80000;
    private const uint CreateNoWindow = 0x08000000;
    private const uint KillOnJobClose = 0x2000;

    private static int Main(string[] args)
    {
        if (args.Length != 3 || !int.TryParse(args[2], out var duration) || duration is < 1 or > 30)
            return 2;
        try
        {
            var root = Path.GetFullPath(args[0]);
            var executable = Path.GetFullPath(Path.Combine(root, args[1]));
            if (!executable.StartsWith(Path.TrimEndingDirectorySeparator(root) + Path.DirectorySeparatorChar,
                                       StringComparison.OrdinalIgnoreCase) || !File.Exists(executable))
                throw new ArgumentException("Expected a target file inside the staged directory");
            if (Directory.EnumerateFileSystemEntries(root, "*", SearchOption.AllDirectories)
                .Prepend(root).Any(path => File.GetAttributes(path).HasFlag(FileAttributes.ReparsePoint)))
                throw new ArgumentException("The input must be a separate local copy without reparse points");
            Console.WriteLine(JsonSerializer.Serialize(Observe(root, executable, duration),
                new JsonSerializerOptions { WriteIndented = true }));
            return 0;
        }
        catch (Exception error)
        {
            Console.Error.WriteLine(error.Message);
            return 1;
        }
    }

    private static object Observe(string directory, string executable, int seconds)
    {
        var profile = $"CorpMobiCoreRecovery.{Guid.NewGuid():N}";
        var result = CreateAppContainerProfile(profile, "MobiCore Recovery observation", "Temporary no-network observation",
                                               IntPtr.Zero, 0, out var sid);
        if (result != 0) Marshal.ThrowExceptionForHR(result);
        var securityId = new SecurityIdentifier(sid).Value;
        try
        {
            RunAcl(directory, "/grant:r", $"*{securityId}:(OI)(CI)RX");
            using var listener = new TcpListener(IPAddress.Loopback, 0);
            listener.Start();
            var port = ((IPEndPoint)listener.LocalEndpoint).Port;
            using (var host = new TcpClient())
            {
                host.Connect(IPAddress.Loopback, port);
                using var accepted = listener.AcceptTcpClient();
            }
            var observer = Path.Combine(AppContext.BaseDirectory, "MobiCoreLoopbackCanary.exe");
            var canaryDirectory = Path.Combine(directory, "_observer_canary");
            Directory.CreateDirectory(canaryDirectory);
            var canary = Path.Combine(canaryDirectory, Path.GetFileName(observer));
            File.Copy(observer, canary, overwrite: true);
            var network = Run(sid, canary, $"--network-canary {port}", 5);
            if (network.ExitCode is not (60 or 63) || listener.Pending())
                throw new InvalidOperationException($"Loopback denial was not verified (canary exit {network.ExitCode?.ToString() ?? "timeout"})");

            return new { Isolation = "AppContainer without declared capabilities; kill-on-close job",
                         LoopbackCanary = network.ExitCode == 60 ? "access denied" : "no connection within 2 s",
                         Target = Path.GetFileName(executable),
                         Observation = Run(sid, executable, "", seconds) };
        }
        finally
        {
            try { RunAcl(directory, "/remove:g", $"*{securityId}"); }
            finally { FreeSid(sid); DeleteAppContainerProfile(profile); }
        }
    }

    private static void RunAcl(string directory, string operation, string identity)
    {
        var start = new ProcessStartInfo(Path.Combine(Environment.SystemDirectory, "icacls.exe")) {
            UseShellExecute = false, CreateNoWindow = true, RedirectStandardOutput = true, RedirectStandardError = true
        };
        foreach (var arg in new[] { directory, operation, identity, "/T", "/Q" }) start.ArgumentList.Add(arg);
        using var acl = Process.Start(start) ?? throw new InvalidOperationException("Unable to start icacls");
        var stdout = acl.StandardOutput.ReadToEndAsync();
        var stderr = acl.StandardError.ReadToEndAsync();
        acl.WaitForExit();
        Task.WaitAll(stdout, stderr);
        if (acl.ExitCode != 0) throw new InvalidOperationException($"icacls exit code {acl.ExitCode}");
    }

    private static Observation Run(IntPtr sid, string target, string arguments, int seconds)
    {
        var size = IntPtr.Zero;
        InitializeProcThreadAttributeList(IntPtr.Zero, 1, 0, ref size);
        var attributes = Marshal.AllocHGlobal(size);
        var capability = Marshal.AllocHGlobal(Marshal.SizeOf<SecurityCapabilities>());
        var job = CreateJobObject(IntPtr.Zero, null);
        var process = new ProcessInformation();
        bool initialized = false;
        try
        {
            Check(job != IntPtr.Zero);
            var limits = new JobLimits { Basic = new BasicJobLimits { Flags = KillOnJobClose } };
            Check(SetInformationJobObject(job, 9, ref limits, (uint)Marshal.SizeOf<JobLimits>()));
            Check(InitializeProcThreadAttributeList(attributes, 1, 0, ref size));
            initialized = true;
            Marshal.StructureToPtr(new SecurityCapabilities { AppContainerSid = sid }, capability, false);
            Check(UpdateProcThreadAttribute(attributes, 0, (IntPtr)0x00020009, capability,
                                           (IntPtr)Marshal.SizeOf<SecurityCapabilities>(), IntPtr.Zero, IntPtr.Zero));
            var startup = new StartupInfoEx {
                Startup = new StartupInfo { Size = Marshal.SizeOf<StartupInfoEx>(), Flags = 1, Show = 0 },
                Attributes = attributes
            };
            var command = new StringBuilder($"\"{target}\" {arguments}");
            Check(CreateProcess(target, command, IntPtr.Zero, IntPtr.Zero, false, CreateSuspended | ExtendedStartupInfo | CreateNoWindow,
                                IntPtr.Zero, Path.GetDirectoryName(target), ref startup, out process));
            Check(AssignProcessToJobObject(job, process.Process));
            VerifyContainerToken(process.Process);
            Check(ResumeThread(process.Thread) != uint.MaxValue);
            var samples = new List<Sample>();
            var modules = new SortedSet<string>(StringComparer.OrdinalIgnoreCase);
            using var observed = TryGetProcess((int)process.ProcessId);
            var clock = Stopwatch.StartNew();
            while (clock.Elapsed.TotalSeconds < seconds && WaitForSingleObject(process.Process, 100) == 0x102)
            {
                try
                {
                    if (observed is not null)
                    {
                        observed.Refresh();
                        samples.Add(new Sample(clock.ElapsedMilliseconds, observed.TotalProcessorTime.TotalMilliseconds, observed.WorkingSet64));
                        foreach (ProcessModule module in observed.Modules) modules.Add(module.ModuleName);
                    }
                }
                catch (InvalidOperationException) { }
                catch (Win32Exception) { }
                Thread.Sleep(150);
            }
            Check(GetExitCodeProcess(process.Process, out var code));
            return new Observation(code == 259 ? null : code, clock.ElapsedMilliseconds, samples, modules);
        }
        finally
        {
            if (process.Process != IntPtr.Zero)
            {
                TerminateProcess(process.Process, 1);
                CloseHandle(process.Process);
            }
            if (process.Thread != IntPtr.Zero) CloseHandle(process.Thread);
            if (job != IntPtr.Zero) CloseHandle(job);
            if (initialized) DeleteProcThreadAttributeList(attributes);
            Marshal.FreeHGlobal(attributes);
            Marshal.FreeHGlobal(capability);
        }
    }

    private static void Check(bool success)
    {
        if (!success) throw new Win32Exception(Marshal.GetLastWin32Error());
    }

    private static Process? TryGetProcess(int id)
    {
        try { return Process.GetProcessById(id); }
        catch (ArgumentException) { return null; }
    }

    private static void VerifyContainerToken(IntPtr process)
    {
        Check(OpenProcessToken(process, 0x8, out var token));
        IntPtr buffer = IntPtr.Zero;
        try
        {
            GetTokenInformation(token, 30, IntPtr.Zero, 0, out var required);
            if (required < sizeof(uint) || required > 4096) throw new InvalidOperationException("Token capabilities size unavailable");
            buffer = Marshal.AllocHGlobal(required);
            Check(GetTokenInformation(token, 29, buffer, sizeof(uint), out _));
            if (Marshal.ReadInt32(buffer) != 1) throw new InvalidOperationException("Expected an AppContainer token");
            Check(GetTokenInformation(token, 30, buffer, required, out _));
            if (Marshal.ReadInt32(buffer) != 0) throw new InvalidOperationException("Unexpected capabilities on the AppContainer token");
        }
        finally
        {
            Marshal.FreeHGlobal(buffer);
            CloseHandle(token);
        }
    }

    private sealed record Sample(long Ms, double CpuMs, long WorkingSetBytes);
    private sealed record Observation(uint? ExitCode, long ObservedMs, List<Sample> Samples, SortedSet<string> Modules);

    [StructLayout(LayoutKind.Sequential)]
    private struct SecurityCapabilities { public IntPtr AppContainerSid; public IntPtr Capabilities; public uint CapabilityCount; public uint Reserved; }
    [StructLayout(LayoutKind.Sequential)]
    private struct StartupInfo
    {
        public int Size;
        public IntPtr Reserved, Desktop, Title;
        public uint X, Y, XSize, YSize, XCount, YCount, FillAttribute, Flags;
        public ushort Show, ReservedCount;
        public IntPtr ReservedBytes, StandardInput, StandardOutput, StandardError;
    }
    [StructLayout(LayoutKind.Sequential)]
    private struct StartupInfoEx { public StartupInfo Startup; public IntPtr Attributes; }
    [StructLayout(LayoutKind.Sequential)]
    private struct ProcessInformation { public IntPtr Process, Thread; public uint ProcessId, ThreadId; }
    [StructLayout(LayoutKind.Sequential)]
    private struct BasicJobLimits
    {
        public long ProcessTime, JobTime;
        public uint Flags;
        public UIntPtr MinimumWorkingSet, MaximumWorkingSet;
        public uint ActiveProcessLimit;
        public UIntPtr Affinity;
        public uint PriorityClass, SchedulingClass;
    }
    [StructLayout(LayoutKind.Sequential)]
    private struct JobLimits
    {
        public BasicJobLimits Basic;
        public ulong IoReads, IoWrites, IoOther, ReadBytes, WriteBytes, OtherBytes;
        public UIntPtr ProcessMemory, JobMemory, PeakProcessMemory, PeakJobMemory;
    }

    [DllImport("userenv.dll", CharSet = CharSet.Unicode)] private static extern int CreateAppContainerProfile(string name, string display, string description, IntPtr capabilities, uint count, out IntPtr sid);
    [DllImport("userenv.dll", CharSet = CharSet.Unicode)] private static extern int DeleteAppContainerProfile(string name);
    [DllImport("advapi32.dll")] private static extern IntPtr FreeSid(IntPtr sid);
    [DllImport("advapi32.dll", SetLastError = true)] private static extern bool OpenProcessToken(IntPtr process, uint access, out IntPtr token);
    [DllImport("advapi32.dll", SetLastError = true)] private static extern bool GetTokenInformation(IntPtr token, int type, IntPtr data, int size, out int required);
    [DllImport("kernel32.dll", SetLastError = true)] private static extern bool InitializeProcThreadAttributeList(IntPtr list, int count, int flags, ref IntPtr size);
    [DllImport("kernel32.dll", SetLastError = true)] private static extern bool UpdateProcThreadAttribute(IntPtr list, uint flags, IntPtr attribute, IntPtr value, IntPtr size, IntPtr previousValue, IntPtr returnSize);
    [DllImport("kernel32.dll")] private static extern void DeleteProcThreadAttributeList(IntPtr list);
    [DllImport("kernel32.dll", EntryPoint = "CreateProcessW", CharSet = CharSet.Unicode, SetLastError = true)] private static extern bool CreateProcess(string application, StringBuilder commandLine, IntPtr processAttributes, IntPtr threadAttributes, bool inherit, uint flags, IntPtr environment, string? currentDirectory, ref StartupInfoEx startup, out ProcessInformation process);
    [DllImport("kernel32.dll", EntryPoint = "CreateJobObjectW", CharSet = CharSet.Unicode, SetLastError = true)] private static extern IntPtr CreateJobObject(IntPtr securityAttributes, string? name);
    [DllImport("kernel32.dll", SetLastError = true)] private static extern bool SetInformationJobObject(IntPtr job, int type, ref JobLimits info, uint length);
    [DllImport("kernel32.dll", SetLastError = true)] private static extern bool AssignProcessToJobObject(IntPtr job, IntPtr process);
    [DllImport("kernel32.dll", SetLastError = true)] private static extern uint ResumeThread(IntPtr thread);
    [DllImport("kernel32.dll", SetLastError = true)] private static extern uint WaitForSingleObject(IntPtr handle, uint milliseconds);
    [DllImport("kernel32.dll", SetLastError = true)] private static extern bool GetExitCodeProcess(IntPtr process, out uint code);
    [DllImport("kernel32.dll", SetLastError = true)] private static extern bool TerminateProcess(IntPtr process, uint code);
    [DllImport("kernel32.dll", SetLastError = true)] private static extern bool CloseHandle(IntPtr handle);
}
