import React from "react";

// A camera's shutter is open for half of each frame, so what it passes over
// is smeared a little along the way it travels. SHUTTER is that smear as a
// share of how far the camera travels in one frame.
export const SHUTTER = 0.145;

// The smear for one frame, across and down, in the pixels of the layer that
// takes it. The layer takes it with `filter: url(#shutter)`.
export const Shutter: React.FC<{ across: number; down: number }> = ({
  across,
  down,
}) => (
  <svg width={0} height={0} style={{ position: "absolute" }}>
    <filter
      id="shutter"
      x="0"
      y="0"
      width="100%"
      height="100%"
      colorInterpolationFilters="sRGB"
    >
      <feGaussianBlur stdDeviation={`${across} ${down}`} />
    </filter>
  </svg>
);
