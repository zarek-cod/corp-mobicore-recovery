using System;

namespace MobiCore.RecoveredEvidence;

// Semantic transcription of Bridge 1.0.2 RVA 0x15ed0. The result is the
// pair of 16-bit coordinates produced before contact framing in RVA 0x25820.
internal static class TouchCoordinateProjection
{
    internal static (ushort X, ushort Y) Project(string orientation, double x, double y)
    {
        // The two comparisons in the native clamp leave NaN in y and replace NaN in x by 1.
        x = x < 0 ? 0 : x <= 1 ? x : 1;
        if (y < 0)
            y = 0;
        else if (y > 1)
            y = 1;

        if (AsciiEquals(orientation, "landscape-b"))
            (x, y) = (y, 1 - x);
        else if (!AsciiEquals(orientation, "portrait"))
            (x, y) = string.Equals(orientation, "portrait-upside-down", StringComparison.OrdinalIgnoreCase)
                ? (1 - x, 1 - y)
                : (1 - y, x);

        return (RoundCoordinate(x), RoundCoordinate(y));
    }

    private static bool AsciiEquals(string actual, string expected)
    {
        if (actual.Length != expected.Length)
            return false;

        for (int index = 0; index < actual.Length; index++)
        {
            char current = actual[index];
            if (current is >= 'A' and <= 'Z')
                current = (char)(current + ('a' - 'A'));
            if (current != expected[index])
                return false;
        }

        return true;
    }

    private static ushort RoundCoordinate(double value) =>
        double.IsNaN(value) ? (ushort)0 : (ushort)Math.Round(value * 65535.0, MidpointRounding.ToEven);
}
