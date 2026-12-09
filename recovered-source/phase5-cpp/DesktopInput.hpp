#pragma once

#include <cstdint>
#include <optional>

namespace mobicore_recovery::desktop_evidence {

struct Point {
    int x;
    int y;
    bool operator==(const Point&) const = default;
};

struct CanvasRect {
    double left;
    double top;
    double width;
    double height;
};

struct CanvasPixel {
    Point point;
    std::uint16_t frameWidth;
    std::uint16_t frameHeight;
    bool operator==(const CanvasPixel&) const = default;
};

struct CanvasWheel {
    CanvasPixel pixel;
    int firstDirection;
    int secondDirection;
    bool operator==(const CanvasWheel&) const = default;
};

struct AbsoluteMouseSample {
    Point position;
    Point delta;
    bool operator==(const AbsoluteMouseSample&) const = default;
};

std::optional<CanvasPixel> canvasPressPixel(CanvasRect rect, double x, double y,
    int frameWidth, int frameHeight);

std::optional<CanvasWheel> canvasWheelSample(CanvasRect rect, double x, double y,
    int frameWidth, int frameHeight, bool hasFrame, bool cursorLocked, int firstDelta, int secondDelta);

AbsoluteMouseSample rawAbsoluteMouse(std::uint16_t normalizedX, std::uint16_t normalizedY,
    int desktopWidth, int desktopHeight, std::optional<Point> previous);

std::optional<char> rawAlphanumericKey(std::uint16_t virtualKey);

}
