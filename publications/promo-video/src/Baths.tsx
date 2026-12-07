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
import { Garden, GARDEN_ENDS, LEAF_PACE, Vignette } from "./Garden";
import { Shutter, SHUTTER } from "./Shutter";
import { FPS, HEIGHT, WIDTH } from "./timing";

// The baths: five shots, cut one after another on notes of the music. Frames
// count from the start of the scene.
//   0 -  70  The pool (f78r): the camera comes in through the leaf and settles.
//  70 - 163  The slide (f75r): the camera follows the chute down to the pool.
// 163 - 242  The beasts (f79v): along the pool, from the woman in the fish's
//            mouth to the animals in the water and beside it.
// 242 - 305  The row (f75v)
// 305 - 369  The arcade (f84r)
//
// scripts/build_baths.py cuts each figure out of its page. Here it lies on
// the page again as a paper figure and drifts a very little. The page under
// it does not move, except that the painted water ripples: the script writes
// the page as a run of poses, each held for three frames.
type ShotName = keyof typeof baths;

const SHOTS: { name: ShotName; length: number }[] = [
  { name: "pool", length: 70 },
  { name: "slide", length: 93 },
  { name: "animals", length: 79 },
  { name: "row", length: 63 },
  { name: "arcade", length: 64 },
];

const HOLD = 3;
const LEAF_CLEARS = 18;
const SHADOW = "70, 48, 20";

const CLAMP = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;

// The stretch of the scan that fills the frame: its left edge, its top edge
// and its width, in scan pixels.
type Camera = { x: number; y: number; across: number };

const tall = (across: number) => (across * HEIGHT) / WIDTH;

// Every camera moves at a steady pace or changes its pace slowly, and none
// stops inside its shot. `frame` counts from the start of the shot.
const CAMERAS: Record<ShotName, (frame: number, length: number) => Camera> = {
  // Comes in through the leaf, carried on by the garden's last move, and
  // settles into a slow push toward the bathers.
  pool: (frame, length) => {
    const settled = 0.0009 * (length - frame);
    const carried = 0.067 * Math.exp(-frame / 10);
    const across = 1440 * Math.exp(settled + carried);
    return { x: 1735 - across / 2, y: 1628 - tall(across) / 2, across };
  },
  // Follows the chute from its head down to the pool at its foot, a little
  // slower as it comes to the pool.
  slide: (frame, length) => {
    const way = frame / length;
    return {
      x: 330,
      y: 150 + 805 * (way + 0.15 * way * (1 - way)),
      across: 1900,
    };
  },
  // Travels along the pool, from the woman in the fish to the beasts.
  animals: (frame, length) => ({
    x: interpolate(frame, [0, length], [700, 1020]),
    y: 3576 - tall(1640),
    across: 1640,
  }),
  // Travels back along the row, right to left.
  row: (frame, length) => ({
    x: interpolate(frame, [0, length], [620, 350]),
    y: 1050,
    across: 1700,
  }),
  // Travels along the arcade and begins to rise, toward the sky.
  arcade: (frame, length) => ({
    x: interpolate(frame, [0, length], [230, 560]),
    y: interpolate(frame, [length - 40, length], [172, 140], {
      ...CLAMP,
      easing: Easing.in(Easing.quad),
    }),
    across: 1800,
  }),
};

// How far apart in time neighbours drift. Where the bathers hold hands they
// keep close together; in the pools each goes its own way.
const APART: Record<ShotName, number> = {
  pool: 1.9,
  slide: 1.3,
  animals: 1.9,
  row: 0.6,
  arcade: 1.1,
};

// A figure's drift: a few pixels each way and a slight turn, slowly. `reach`
// is how far the figure stretches from its middle: a long one turns less, so
// that its ends travel no further than a small one's.
const drift = (place: number, apart: number, reach: number, frame: number) => {
  const turns = (frame / FPS) * 2 * Math.PI;
  const turn = Math.min(0.9, ((3.4 / reach) * 180) / Math.PI);
  return {
    x: 3.2 * Math.sin(0.3 * turns + 1.0 + apart * place),
    y: 2.6 * Math.sin(0.37 * turns + 2.3 + 1.3 * apart * place),
    turn: turn * Math.sin(0.26 * turns + 0.5 + 0.8 * apart * place),
  };
};

// What the camera passes over is smeared along the way it travels. This is
// that smear, across and down, in scan pixels.
const smearOf = (name: ShotName, frame: number, length: number) => {
  const before = CAMERAS[name](frame - 0.5, length);
  const after = CAMERAS[name](frame + 0.5, length);
  const across = after.x + after.across / 2 - before.x - before.across / 2;
  const down =
    after.y + tall(after.across) / 2 - before.y - tall(before.across) / 2;
  return { x: SHUTTER * Math.abs(across), y: SHUTTER * Math.abs(down) };
};

const Shot: React.FC<{ name: ShotName; frame: number; length: number }> = ({
  name,
  frame,
  length,
}) => {
  const { water, figures, box } = baths[name];
  const pose = Math.floor(frame / HOLD) % water.length;
  const camera = CAMERAS[name](frame, length);
  const perPixel = WIDTH / camera.across;
  const smear = smearOf(name, frame, length);
  const smeared = smear.x + smear.y > 0.2;
  // Everything inside is laid out in scan pixels, from the corner of `box`.
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {smeared ? <Shutter across={smear.x} down={smear.y} /> : null}
      <div
        style={{
          position: "absolute",
          left: (box[0] - camera.x) * perPixel,
          top: (box[1] - camera.y) * perPixel,
          width: box[2] - box[0],
          height: box[3] - box[1],
          transformOrigin: "0 0",
          transform: `scale(${perPixel})`,
          filter: smeared ? "url(#shutter)" : undefined,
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
            const reach =
              Math.hypot(
                figure.box[2] - figure.box[0],
                figure.box[3] - figure.box[1],
              ) / 2;
            const moved = drift(place, APART[name], reach, frame);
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

// The camera went into the great leaf at the end of the garden. It keeps
// going at the same pace, the green thins, and the pool is on the far side.
const ThroughTheLeaf: React.FC<{ frame: number }> = ({ frame }) => {
  const clears = interpolate(frame, [0, LEAF_CLEARS], [0, 1], {
    ...CLAMP,
    easing: Easing.inOut(Easing.quad),
  });
  return (
    <AbsoluteFill
      style={{
        opacity: 1 - clears,
        transform: `scale(${Math.exp(LEAF_PACE * (frame + 1))})`,
      }}
    >
      <Freeze frame={GARDEN_ENDS - 1}>
        <Garden />
      </Freeze>
    </AbsoluteFill>
  );
};

// The shot on screen at a frame of the scene, and the frame it began on.
const shotAt = (frame: number) => {
  let from = 0;
  for (const shot of SHOTS) {
    if (frame < from + shot.length) {
      return { ...shot, from };
    }
    from += shot.length;
  }
  const last = SHOTS[SHOTS.length - 1];
  return { ...last, from: from - last.length };
};

export const Baths: React.FC = () => {
  const frame = useCurrentFrame();
  const { name, length, from } = shotAt(frame);
  return (
    <AbsoluteFill>
      <Shot name={name} frame={frame - from} length={length} />
      <Vignette />
      {frame < LEAF_CLEARS ? <ThroughTheLeaf frame={frame} /> : null}
    </AbsoluteFill>
  );
};
