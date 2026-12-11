import React from "react";

// A camera's shutter is open for half of each frame, so what it passes over
// is smeared a little along the way it travels. SHUTTER is that smear as a
// share of how far the camera travels in one frame.
export const SHUTTER = 0.145;

// The smear for one frame, across and down, in the pixels of the layer that
// takes it. The layer takes it with `filter: url(#name)`. Each scene gives
// its own name, because two scenes are on screen at once while one dissolves
// into the other.
export const Shutter: React.FC<{
  name: string;
  across: number;
  down: number;
}> = ({ name, across, down }) => (
  <svg width={0} height={0} style={{ position: "absolute" }}>
    <filter
      id={name}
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
