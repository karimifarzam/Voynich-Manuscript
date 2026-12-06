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
import { FPS, WIDTH } from "./timing";

// The baths: five shots of 2.3 seconds each, cut one after another. Frames
// count from the start of the scene.
//   0 -  69  The pool (f78r)
//  69 - 138  The slide (f75r): the camera follows the chute down to the pool.
// 138 - 207  The chain (f81r)
// 207 - 276  The row (f75v)
// 276 - 345  The arcade (f84r)
//
// scripts/build_baths.py cuts each bather out of her page. Here she lies on
// it again as a paper figure and drifts a very little. The page under her
// does not move, except that the painted water ripples: the script writes
// the page as a run of poses, each held for three frames.
const SHOT = 69;
const HOLD = 3;
const LEAF_LIFTS = 12;
const SHADOW = "70, 48, 20";

const CLAMP = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;

type ShotName = keyof typeof baths;

// Cut-outs hold each pose for two frames; the camera moves on every frame.
const onTwos = (frame: number) => Math.floor(frame / 2) * 2;

// The stretch of the scan that fills the frame: its left edge, its top edge
// and its width, in scan pixels.
type Camera = { x: number; y: number; across: number };

const CAMERAS: Record<ShotName, (frame: number) => Camera> = {
  // Pulls back out of the green water, then pushes slowly in again.
  pool: (frame) => {
    const back = interpolate(frame, [0, 34], [0, 1], {
      ...CLAMP,
      easing: Easing.out(Easing.cubic),
    });
    const across =
      interpolate(back, [0, 1], [880, 1600]) -
      interpolate(frame, [34, SHOT], [0, 50], CLAMP);
    return { x: 1740 - across / 2, y: 1625 - (across * 9) / 32, across };
  },
  // Follows the chute from its head down to the pool at its foot.
  slide: (frame) => ({
    x: 430,
    y: interpolate(frame, [0, SHOT], [160, 1060], {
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
  // Travels along the arcade.
  arcade: (frame) => ({
    x: interpolate(frame, [0, SHOT], [150, 580]),
    y: interpolate(frame, [34, SHOT], [172, 140], {
      ...CLAMP,
      easing: Easing.in(Easing.quad),
    }),
    across: 1800,
  }),
};

// How far apart in time neighbours drift. Where the bathers hold hands they
// keep close together; in the pool each goes her own way.
const APART: Record<ShotName, number> = {
  pool: 1.9,
  slide: 1.3,
  chain: 0.6,
  row: 0.6,
  arcade: 1.1,
};

const ORDER: ShotName[] = ["pool", "slide", "chain", "row", "arcade"];

// A bather's drift: a few pixels each way and a slight turn, slowly.
const drift = (place: number, apart: number, frame: number) => {
  const turns = (onTwos(frame) / FPS) * 2 * Math.PI;
  return {
    x: 3.2 * Math.sin(0.3 * turns + 1.0 + apart * place),
    y: 2.6 * Math.sin(0.37 * turns + 2.3 + 1.3 * apart * place),
    turn: 0.9 * Math.sin(0.26 * turns + 0.5 + 0.8 * apart * place),
  };
};

const Shot: React.FC<{ name: ShotName; frame: number }> = ({ name, frame }) => {
  const { water, figures, box } = baths[name];
  const pose = Math.floor(frame / HOLD) % water.length;
  const camera = CAMERAS[name](frame);
  const perPixel = WIDTH / camera.across;
  // Everything inside is laid out in scan pixels, from the corner of `box`.
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <div
        style={{
          position: "absolute",
          left: (box[0] - camera.x) * perPixel,
          top: (box[1] - camera.y) * perPixel,
          width: box[2] - box[0],
          height: box[3] - box[1],
          transformOrigin: "0 0",
          transform: `scale(${perPixel})`,
        }}
      >
        <Img
          src={staticFile(water[pose])}
          style={{ position: "absolute", left: 0, top: 0, maxWidth: "none" }}
        />
        {/* One shadow for all the figures together, so that none falls
            where two of them touch. */}
        <div
          style={{
            position: "absolute",
            inset: 0,
            filter: `drop-shadow(2px 3px 2.5px rgba(${SHADOW}, 0.45))`,
          }}
        >
          {figures.map((figure, place) => {
            const moved = drift(place, APART[name], frame);
            return (
              <Img
                key={figure.file}
                src={staticFile(figure.file)}
                style={{
                  position: "absolute",
                  left: figure.box[0] - box[0],
                  top: figure.box[1] - box[1],
                  maxWidth: "none",
                  transformOrigin: `${figure.pivot[0] - figure.box[0]}px ${figure.pivot[1] - figure.box[1]}px`,
                  transform: `translate(${moved.x}px, ${moved.y}px) rotate(${moved.turn}deg)`,
                }}
              />
            );
          })}
        </div>
      </div>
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
