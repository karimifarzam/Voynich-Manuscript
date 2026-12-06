import React from "react";
import {
  AbsoluteFill,
  Easing,
  Freeze,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import baths from "./baths.manifest.json";
import { Garden, GARDEN_ENDS, Vignette } from "./Garden";
import { WIDTH } from "./timing";

// The baths: five shots of two seconds each, cut one after another. Frames
// count from the start of the scene.
//   0 -  60  The pool (f78r): seven bathers bob and tilt their heads.
//  60 - 120  The slide (f75r): the camera follows the chute down to the pool.
// 120 - 180  The chain (f81r): a wave runs down the line of joined hands.
// 180 - 240  The row (f75v): ten heads duck and come up in turn.
// 240 - 300  The arcade (f84r): everyone splashes at once.
//
// The figures' movement is in the pictures themselves: scripts/build_baths.py
// writes twenty poses for each shot. Here each pose is held for three frames
// and the camera moves over it on every frame.
const SHOT = 60;
const HOLD = 3;
const LEAF_LIFTS = 10;

const CLAMP = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;

type ShotName = keyof typeof baths;

// The stretch of the scan that fills the frame: its left edge, its top edge
// and its width, in scan pixels.
type Camera = { x: number; y: number; across: number };

const CAMERAS: Record<ShotName, (frame: number) => Camera> = {
  // Pulls back out of the green water, then pushes slowly in again.
  pool: (frame) => {
    const back = interpolate(frame, [0, 22], [0, 1], {
      ...CLAMP,
      easing: Easing.out(Easing.cubic),
    });
    const across =
      interpolate(back, [0, 1], [880, 1600]) -
      interpolate(frame, [22, SHOT], [0, 70], CLAMP);
    return { x: 1740 - across / 2, y: 1625 - (across * 9) / 32, across };
  },
  // Follows the chute from its head down to the pool at its foot.
  slide: (frame) => ({
    x: 430,
    y: interpolate(frame, [2, 56], [160, 1060], {
      ...CLAMP,
      easing: Easing.inOut(Easing.quad),
    }),
    across: 1700,
  }),
  // Travels along the line, left to right.
  chain: (frame) => ({
    x: interpolate(frame, [0, SHOT], [400, 700]),
    y: 140,
    across: 1340,
  }),
  // Travels back along the row, right to left.
  row: (frame) => ({
    x: interpolate(frame, [0, SHOT], [620, 350]),
    y: 1050,
    across: 1700,
  }),
  // Travels along the arcade and begins to rise.
  arcade: (frame) => ({
    x: interpolate(frame, [0, SHOT], [150, 580]),
    y: interpolate(frame, [30, SHOT], [172, 140], {
      ...CLAMP,
      easing: Easing.in(Easing.quad),
    }),
    across: 1800,
  }),
};

const ORDER: ShotName[] = ["pool", "slide", "chain", "row", "arcade"];

const Shot: React.FC<{ name: ShotName; frame: number }> = ({ name, frame }) => {
  const { files, box } = baths[name];
  const pose = Math.min(Math.floor(frame / HOLD), files.length - 1);
  const camera = CAMERAS[name](frame);
  const perPixel = WIDTH / camera.across;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Img
        src={staticFile(files[pose])}
        style={{
          position: "absolute",
          left: (box[0] - camera.x) * perPixel,
          top: (box[1] - camera.y) * perPixel,
          width: (box[2] - box[0]) * perPixel,
          height: (box[3] - box[1]) * perPixel,
          maxWidth: "none",
        }}
      />
    </AbsoluteFill>
  );
};

// The great leaf that closed the garden lifts away and the pool is under it.
const LeafLifts: React.FC<{ frame: number }> = ({ frame }) => {
  const lift = interpolate(frame, [0, LEAF_LIFTS], [0, 1], CLAMP);
  return (
    <AbsoluteFill
      style={{
        opacity: 1 - lift * lift,
        transform: `scale(${1 + 0.6 * lift})`,
      }}
    >
      <Freeze frame={GARDEN_ENDS - 1}>
        <Garden />
      </Freeze>
    </AbsoluteFill>
  );
};

export const Baths: React.FC = () => {
  const frame = useCurrentFrame();
  const index = Math.min(Math.floor(frame / SHOT), ORDER.length - 1);
  return (
    <AbsoluteFill>
      <Shot name={ORDER[index]} frame={frame - index * SHOT} />
      <Vignette />
      {frame < LEAF_LIFTS ? <LeafLifts frame={frame} /> : null}
    </AbsoluteFill>
  );
};
