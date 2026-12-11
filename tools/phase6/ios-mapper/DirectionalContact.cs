using BleHid.Core;

namespace UsbTouch;

public static class DirectionalContact
{
    // Pure branch of RVA 0xb5f0 with the rotation flag at mapper+0x74b disabled.
    // The caller has already selected a nonzero movement vector and a positive aspect.
    public static (double X, double Y) Project(
        TouchGameProfile.JoystickZone zone, double xDirection, double yDirection,
        double magnitude, double aspect, double anchoredY)
    {
        double length = Math.Sqrt(xDirection * xDirection + yDirection * yDirection);
        if (!(length > 0))
            throw new ArgumentOutOfRangeException(nameof(xDirection), "A nonzero movement vector is required.");
        if (!(aspect > 0))
            throw new ArgumentOutOfRangeException(nameof(aspect), "A positive aspect is required.");

        double x = zone.X + (xDirection / length * zone.Radius * magnitude) / aspect;
        double lowerBoost = yDirection < 0 ? ClampOrdered(zone.ForwardBoost, 1.0, 3.5) : 1.0;
        double upperBoost = yDirection > 0 ? ClampOrdered(zone.ReverseBoost, 1.0, 3.0) : 1.0;
        double y = lowerBoost * zone.Radius * (yDirection / length) * upperBoost * magnitude
            + (zone.SmartReverse ? anchoredY : zone.Y);
        double maxY = zone.SmartReverse && yDirection > 0 ? 0.965 : 0.995;
        return (ClampOrdered(x, 0.005, 0.995), ClampOrdered(y, 0.005, maxY));
    }

    // Geometric portion of the rotated branch at RVA 0xb5f0, after the caller updates
    // its angle and gain. It returns the rotated unit vector before contact-state offsets.
    public static (double X, double Y, double Magnitude) RotateDirection(
        double xDirection, double yDirection, double radians, double magnitude, double gain)
    {
        double length = Math.Sqrt(xDirection * xDirection + yDirection * yDirection);
        if (!(length > 0))
            throw new ArgumentOutOfRangeException(nameof(xDirection), "A nonzero movement vector is required.");
        double x = xDirection / length;
        double y = yDirection / length;
        double cosine = Math.Cos(radians);
        double sine = Math.Sin(radians);
        return (x * cosine - y * sine, y * cosine + sine * x, magnitude * gain);
    }

    private static double ClampOrdered(double value, double minimum, double maximum)
    {
        if (!(minimum <= value))
            return minimum;
        return value <= maximum ? value : maximum;
    }
}
