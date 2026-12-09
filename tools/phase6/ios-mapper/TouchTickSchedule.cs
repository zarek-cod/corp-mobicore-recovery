namespace MobiCoreIosBridge;

public readonly record struct TouchTickSchedule(long CounterFrequency)
{
    // The timing branch of BridgeEngine at RVA 0x247c0 uses QPC ticks.
    public long Interval => CounterFrequency * 2 / 1000;

    public long NextDeadline(long lastDeadline) => lastDeadline + Interval;

    public long? RelativeTimerDueTime(long deadline, long beforeWait)
    {
        long remaining = deadline - beforeWait;
        if (remaining <= 0)
            return null;
        long timeIn100ns = remaining * 10_000_000 / CounterFrequency;
        return timeIn100ns > 1500 ? -timeIn100ns : null;
    }

    public long AnchorAfterWait(long deadline, long afterWait, bool eventSignaled) =>
        eventSignaled || afterWait - deadline > Interval ? afterWait : deadline;
}
