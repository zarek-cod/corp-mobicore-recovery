#pragma once

#include <array>
#include <optional>

namespace mobicore_recovery::desktop_evidence {

struct CutFramePixels {
    std::array<double, 4> corners;
    double border;
    bool hasInnerBorder;
};

std::optional<CutFramePixels> cutFramePixels(double itemWidth, double itemHeight,
    double pixelWidth, double pixelHeight, double scaleX, double scaleY,
    double cutSize, double borderWidth, bool borderVisible, std::array<bool, 4> cutCorners);

bool cutFramePixelOriginChanged(bool visible, std::optional<double> devicePixelRatio,
    std::array<double, 2> sceneOrigin, std::array<double, 2> previousOrigin);

}
