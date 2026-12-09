#pragma once

namespace mobicore_recovery::contracts {

// Numeric write predicate in CutFrameItem's Qt metacall, cases 2 and 3.
inline bool cutFrameDimensionChanged(double previous, double incoming) noexcept
{
    const double oldMagnitude = previous < 0.0 ? -previous : previous;
    const double newMagnitude = incoming < 0.0 ? -incoming : incoming;
    const double smallerMagnitude = newMagnitude <= oldMagnitude ? newMagnitude : oldMagnitude;
    const double delta = previous - incoming;
    const double deltaMagnitude = delta < 0.0 ? -delta : delta;

    return smallerMagnitude < deltaMagnitude * 1.0e12;
}

}
