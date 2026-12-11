using BleHid.Core;
using MobiCoreIosBridge;
using UsbTouch;

static void Close(double actual, double expected)
{
    if (!double.IsFinite(actual) || Math.Abs(actual - expected) > 1e-12)
        throw new InvalidOperationException($"Expected {expected}, found {actual}");
}

var zone = new TouchGameProfile.JoystickZone { X = 0.4, Y = 0.5, Radius = 0.2 };
var horizontal = DirectionalContact.Project(zone, 4, 0, 0.5, 2, 0.7);
Close(horizontal.X, 0.45);
Close(horizontal.Y, 0.5);

zone.ForwardBoost = 9;
Close(DirectionalContact.Project(zone, 0, -2, 0.5, 2, 0.7).Y, 0.15);
zone.ReverseBoost = 9;
Close(DirectionalContact.Project(zone, 0, 2, 0.5, 2, 0.7).Y, 0.8);

zone.SmartReverse = true;
Close(DirectionalContact.Project(zone, 0, 2, 0.5, 2, 0.9).Y, 0.965);
Close(DirectionalContact.Project(zone, 0, -2, 3, 2, 0.5).Y, 0.005);
Close(DirectionalContact.Project(zone, 2, 0, 50, 2, 0.5).X, 0.995);
zone.ForwardBoost = double.NaN;
zone.X = double.NaN;
var unordered = DirectionalContact.Project(zone, 0, -2, 0.5, 2, 0.5);
Close(unordered.X, 0.005);
Close(unordered.Y, 0.4);

Console.WriteLine("9 directional contact assertions passed");

var schedule = new TouchTickSchedule(10_000_000);
if (schedule.Interval != 20_000 || schedule.NextDeadline(60_000) != 80_000 ||
    schedule.RelativeTimerDueTime(80_000, 78_499) != -1501 ||
    schedule.RelativeTimerDueTime(80_000, 78_500) is not null ||
    schedule.RelativeTimerDueTime(80_000, 80_001) is not null ||
    schedule.AnchorAfterWait(80_000, 100_000, false) != 80_000 ||
    schedule.AnchorAfterWait(80_000, 100_001, false) != 100_001 ||
    schedule.AnchorAfterWait(80_000, 78_000, true) != 78_000)
    throw new InvalidOperationException("Touch tick scheduling differs at a recovered boundary");
Console.WriteLine("8 touch tick assertions passed");

var quarterTurn = DirectionalContact.RotateDirection(7, 0, Math.PI / 2, 0.8, 0.5);
Close(quarterTurn.X, 0);
Close(quarterTurn.Y, 1);
Close(quarterTurn.Magnitude, 0.4);
var identity = DirectionalContact.RotateDirection(3, -4, 0, 1, 1);
Close(identity.X, 0.6);
Close(identity.Y, -0.8);
Console.WriteLine("5 direction rotation assertions passed");
