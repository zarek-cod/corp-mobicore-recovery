#include "../../recovered-source/phase6-cpp/CutFramePixels.hpp"

#include <cstdlib>

using mobicore_recovery::desktop_evidence::cutFramePixels;
using mobicore_recovery::desktop_evidence::cutFramePixelOriginChanged;

int main()
{
    const auto normal = cutFramePixels(100, 80, 150, 160, 1.5, 2.0, 50, 0.2, true,
        {true, false, true, false});
    if (!normal || normal->corners != std::array<double, 4>{42, 0, 42, 0} ||
        normal->border != 1 || !normal->hasInnerBorder) {
        return EXIT_FAILURE;
    }
    const auto small = cutFramePixels(8, 8, 8, 8, 1, 1, 2, 4, true, {true, true, true, true});
    if (!small || small->border != 4 || small->hasInnerBorder) {
        return EXIT_FAILURE;
    }
    const auto transparent = cutFramePixels(8, 8, 8, 8, 1, 1, -1, 4, false, {true, true, true, true});
    if (!transparent || transparent->corners != std::array<double, 4>{0, 0, 0, 0} ||
        transparent->border != 0 || transparent->hasInnerBorder) {
        return EXIT_FAILURE;
    }
    if (cutFramePixels(8, 8, 0.9, 8, 1, 1, 2, 1, true, {true, true, true, true})) {
        return EXIT_FAILURE;
    }
    if (cutFramePixelOriginChanged(false, 2.0, {350, 400}, {0.5, 0.5}) ||
        cutFramePixelOriginChanged(true, 2.0, {-0.2, 1.25}, {0.60005, 0.5}) ||
        !cutFramePixelOriginChanged(true, 2.0, {-0.2, 1.25}, {0.6002, 0.5}) ||
        !cutFramePixelOriginChanged(true, 2.0, {-0.2, 1.25}, {0.6, 0.6}) ||
        cutFramePixelOriginChanged(true, std::nullopt, {0, 0}, {-1, -1}) ||
        !cutFramePixelOriginChanged(true, std::nullopt, {0, 0}, {-1, 0})) {
        return EXIT_FAILURE;
    }
}
