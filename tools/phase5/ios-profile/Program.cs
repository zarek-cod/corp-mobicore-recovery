using System;
using BleHid.Core;
using MobiCore.RecoveredEvidence;

var profile = new TouchGameProfile();
Check("orientation", profile.Orientation == "landscape-a");
Check("toggle key", profile.ToggleKey == "`");
Check("drag shot", profile.DragShot is null);
CheckBits("aspect", profile.Aspect, 0x40014ef40991f1a5);
Check("buttons initially empty", profile.Buttons.Count == 0);

var joystick = profile.Joystick;
CheckBits("joystick X", joystick.X, 0x3fc083126e978d50);
CheckBits("joystick Y", joystick.Y, 0x3fe9b22d0e560419);
CheckBits("joystick radius", joystick.Radius, 0x3fbc28f5c28f5c29);
Check("joystick keys", (joystick.Up, joystick.Left, joystick.Down, joystick.Right) == ("w", "a", "s", "d"));
CheckBits("forward boost", joystick.ForwardBoost, 0x3ff0000000000000);
CheckBits("reverse boost", joystick.ReverseBoost, 0x3ff0000000000000);
Check("smart reverse", !joystick.SmartReverse);

var look = profile.Look;
CheckBits("look X", look.X, 0x3fe3d70a3d70a3d7);
CheckBits("look Y", look.Y, 0x3fdccccccccccccd);
CheckBits("look radius", look.Radius, 0x3fd3333333333333);
CheckBits("sensitivity", look.Sensitivity, 0x3f43a92a30553261);
Check("invert Y", !look.InvertY);

var button = new TouchGameProfile.TouchButton();
Check("button key", button.Key == string.Empty);
Check("button defaults", button.X == 0 && button.Y == 0 && button.Name is null &&
                         button.Hold is null && button.Aim is null);

profile.Buttons.Add(button);
Check("new profile uses independent state", new TouchGameProfile().Buttons.Count == 0);
profile.Joystick.X = 0.5;
Check("joystick coordinate accessor", profile.Joystick.X == 0.5);
Console.WriteLine("21 TouchGameProfile evidence assertions passed");

Check("portrait", TouchCoordinateProjection.Project("portrait", 0.25, 0.75) == (16384, 49151));
Check("landscape A", TouchCoordinateProjection.Project("landscape-a", 0.25, 0.75) == (16384, 16384));
Check("landscape B", TouchCoordinateProjection.Project("LANDSCAPE-B", 0.25, 0.75) == (49151, 49151));
Check("portrait upside down", TouchCoordinateProjection.Project("portrait-upside-down", 0.25, 0.75) == (49151, 16384));
Check("unrecognized orientation", TouchCoordinateProjection.Project("", 0.25, 0.75) == (16384, 16384));
Check("coordinate bounds", TouchCoordinateProjection.Project("portrait", -0.2, 1.2) == (0, 65535));
Check("even-rounding midpoint", TouchCoordinateProjection.Project("portrait", 0.5, 2.5 / 65535.0) == (32768, 2));
Check("NaN handling", TouchCoordinateProjection.Project("portrait", double.NaN, double.NaN) == (65535, 0));
Console.WriteLine("8 coordinate projection evidence assertions passed");

static void Check(string name, bool condition)
{
    if (!condition)
        throw new InvalidOperationException($"Evidence check failed for {name}");
}

static void CheckBits(string name, double value, long expectedBits) =>
    Check(name, BitConverter.DoubleToInt64Bits(value) == expectedBits);
