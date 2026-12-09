using System.Collections.Generic;

namespace BleHid.Core;

// Editable reconstruction of the original declarations and observed constructor
// behavior. Source: MobiCoreIosBridge 1.0.2.0, NativeFormat type 0x8aab
// and constructor RVA 0x1d980. The RVAs below belong to the original PE.
public sealed class TouchGameProfile
{
    public string Orientation { get; set; } = "landscape-a";
    public double Aspect { get; set; } = 2.163551401869159;
    public string ToggleKey { get; set; } = "`";
    public bool? DragShot { get; set; }
    public JoystickZone Joystick { get; set; } = new();
    public LookZone Look { get; set; } = new();
    public List<TouchButton> Buttons { get; set; } = new();

    // NativeFormat type 0xe262, constructor RVA 0x3a650.
    public sealed class JoystickZone
    {
        public double X { get; set; } = 0.129;
        public double Y { get; set; } = 0.803;
        public double Radius { get; set; } = 0.11;
        public string Up { get; set; } = "w";
        public string Left { get; set; } = "a";
        public string Down { get; set; } = "s";
        public string Right { get; set; } = "d";
        public double ForwardBoost { get; set; } = 1.0;
        public bool SmartReverse { get; set; }
        public double ReverseBoost { get; set; } = 1.0;
    }

    // NativeFormat type 0xe2db, constructor RVA 0x3a760.
    public sealed class LookZone
    {
        public double X { get; set; } = 0.62;
        public double Y { get; set; } = 0.45;
        public double Radius { get; set; } = 0.3;
        public double Sensitivity { get; set; } = 0.0006;
        public bool InvertY { get; set; }
    }

    // NativeFormat type 0xe327, constructor RVA 0x3a7e0.
    public sealed class TouchButton
    {
        public string Key { get; set; } = string.Empty;
        public double X { get; set; }
        public double Y { get; set; }
        public string? Name { get; set; }
        public bool? Hold { get; set; }
        public bool? Aim { get; set; }
    }
}
