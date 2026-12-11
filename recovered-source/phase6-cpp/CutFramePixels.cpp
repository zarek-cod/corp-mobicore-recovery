#include "CutFramePixels.hpp"

#include <algorithm>
#include <cmath>

namespace mobicore_recovery::desktop_evidence {

// Pixel bounds from the CutFrameItem paint path at 0x141a9d1d0.
// Inputs begin after the original window, opacity and scene-transform checks.
std::optional<CutFramePixels> cutFramePixels(double itemWidth, double itemHeight,
    double pixelWidth, double pixelHeight, double scaleX, double scaleY,
    double cutSize, double borderWidth, bool borderVisible, std::array<bool, 4> cutCorners)
{
    if (itemWidth <= 0.0 || itemHeight <= 0.0 || pixelWidth < 1.0 || pixelHeight < 1.0) {
        return std::nullopt;
    }

    const double constrainedCut = std::clamp(cutSize, 0.0, 0.35 * std::min(itemWidth, itemHeight));
    const double corner = std::floor(constrainedCut * std::min(scaleX, scaleY) + 0.5);
    std::array<double, 4> corners{};
    for (std::size_t i = 0; i < corners.size(); ++i) {
        corners[i] = cutCorners[i] ? corner : 0.0;
    }

    const bool drawBorder = borderVisible && borderWidth > 0.0;
    const double border = drawBorder ? std::max(1.0, std::floor(scaleX * borderWidth + 0.5)) : 0.0;
    const double innerThreshold = 2.0 * border + 1.0;
    return CutFramePixels{corners, border, drawBorder && pixelWidth > innerThreshold && pixelHeight > innerThreshold};
}

// Visibility update at 0x141a9ca60, called from the item-change handler.
bool cutFramePixelOriginChanged(bool visible, std::optional<double> devicePixelRatio,
    std::array<double, 2> sceneOrigin, std::array<double, 2> previousOrigin)
{
    if (!visible) {
        return false;
    }
    for (std::size_t axis = 0; axis < sceneOrigin.size(); ++axis) {
        double origin = -1.0;
        if (devicePixelRatio) {
            const double scaled = sceneOrigin[axis] * *devicePixelRatio;
            origin = scaled - std::floor(scaled);
        }
        if (std::abs(origin - previousOrigin[axis]) > 0.0001) {
            return true;
        }
    }
    return false;
}

}
