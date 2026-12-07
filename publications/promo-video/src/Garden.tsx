import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import garden from "./garden.manifest.json";
import plates from "./plate.manifest.json";
import { FPS, HEIGHT, SCENES, WIDTH } from "./timing";

// The garden: one move forward. Frames count from the start of the scene.
//   0 -  76  The page: a real page; its plant lifts slowly off the vellum.
//            From frame 40 the page dissolves into the garden.
//  40 - 205  The garden: the camera travels toward the plant with the great
//            round leaf and on into the leaf itself, until the frame holds
//            nothing but its green. The other plants stand up as cut-outs
//            one after another as it comes.
const PAGE_FADES = 40;
const PAGE_ENDS = 76;
const TRAVEL_STARTS = PAGE_FADES;
export const GARDEN_ENDS = SCENES[0].to - SCENES[0].from;

const CLAMP = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;
const SHADOW = "70, 48, 20";

type LayerName = keyof typeof garden;

const Vellum: React.FC<{ scale: number }> = ({ scale }) => (
  <AbsoluteFill
    style={{ transform: `scale(${scale})`, transformOrigin: "50% 45%" }}
  >
    <Img
      src={staticFile(plates.vellum.file)}
      style={{ width: "100%", height: "100%", objectFit: "cover" }}
    />
  </AbsoluteFill>
);

export const Vignette: React.FC = () => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(ellipse at 50% 50%, rgba(${SHADOW}, 0) 55%, rgba(${SHADOW}, 0.3) 100%)`,
    }}
  />
);

// ---------------------------------------------------------------------------
// The page
// ---------------------------------------------------------------------------

const Page: React.FC<{ frame: number }> = ({ frame }) => {
  const plate = plates.page_f9v;
  const close = garden.f9v_close;
  const whole = garden.f9v;

  // Scan pixels to frame pixels: the plate fills the frame.
  const perPixel = WIDTH / (plate.box[2] - plate.box[0]);
  const left = (close.box[0] - plate.box[0]) * perPixel;
  const top = (close.box[1] - plate.box[1]) * perPixel;
  const width = (close.box[2] - close.box[0]) * perPixel;
  const height = (close.box[3] - close.box[1]) * perPixel;

  // The plant turns about its foot, which is below the bottom of the frame.
  const footAcross =
    (whole.box[0] + whole.foot * (whole.box[2] - whole.box[0]) - close.box[0]) /
    (close.box[2] - close.box[0]);
  const footDown =
    (whole.box[3] - close.box[1]) / (close.box[3] - close.box[1]);

  const push = interpolate(frame, [0, PAGE_ENDS], [1, 1.08]);
  const lift = interpolate(frame, [12, 52], [0, 1], {
    ...CLAMP,
    easing: Easing.inOut(Easing.cubic),
  });
  const sway = lift * 0.9 * Math.sin((frame / FPS) * Math.PI * 1.6 + 0.4);

  return (
    <AbsoluteFill
      style={{ transform: `scale(${push})`, transformOrigin: "62% 42%" }}
    >
      <Img
        src={staticFile(plate.file)}
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />
      <Img
        src={staticFile(close.file)}
        style={{
          position: "absolute",
          left,
          top,
          width,
          height,
          transformOrigin: `${footAcross * 100}% ${footDown * 100}%`,
          transform: `translate(${-5 * lift}px, ${-9 * lift}px) scale(${1 + 0.03 * lift}) rotate(${sway}deg)`,
          filter: `drop-shadow(${12 * lift}px ${16 * lift}px ${1 + 9 * lift}px rgba(${SHADOW}, ${0.42 * lift}))`,
        }}
      />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------------
// The way in
// ---------------------------------------------------------------------------

// A plant standing in the garden. x is how far it stands to the right of the
// middle, z how far into the garden, height how tall it is. All three are in
// frame pixels as seen from FOCAL away.
type Standing = {
  name: LayerName;
  x: number;
  z: number;
  height: number;
  flip?: boolean;
  sway: number;
  phase: number;
};

const FOCAL = 1100; // a plant this far from the camera shows at its own size
const HORIZON = 440; // where the ground runs out, in pixels from the top
const EYE = 400; // how high the camera is above the ground at the start

// The plant the camera is making for, and the others round and behind it,
// in the order in which they stand up.
const GOAL: Standing = {
  name: "f2v",
  x: 20,
  z: 3700,
  height: 900,
  sway: 1.1,
  phase: 4.0,
};
const OTHERS: Standing[] = [
  { name: "f46v", x: -700, z: 3330, height: 520, sway: 1.1, phase: 0.5 },
  { name: "f34v", x: 760, z: 3380, height: 520, sway: 0.9, phase: 3.7 },
  { name: "f16v", x: -560, z: 3520, height: 700, sway: 1.7, phase: 2.2 },
  { name: "f6v", x: 600, z: 3580, height: 720, sway: 1.5, phase: 5.1 },
  { name: "f9v", x: -1060, z: 3700, height: 760, sway: 2.0, phase: 0.8 },
  { name: "f56r", x: 1100, z: 3760, height: 700, sway: 1.6, phase: 4.3 },
  { name: "f3r", x: -400, z: 3900, height: 640, sway: 1.5, phase: 5.2 },
  { name: "f40v", x: 470, z: 3960, height: 700, sway: 1.2, phase: 2.7 },
  { name: "f17r", x: -1500, z: 4150, height: 700, sway: 1.8, phase: 1.5 },
  { name: "f93r", x: 1560, z: 4200, height: 720, sway: 1.3, phase: 3.1 },
  { name: "f33r", x: -820, z: 4300, height: 680, sway: 1.2, phase: 5.8 },
  { name: "f25v", x: 900, z: 4380, height: 700, sway: 1.4, phase: 1.3 },
  { name: "f11v", x: -260, z: 4500, height: 560, sway: 0.8, phase: 1.9 },
  { name: "f40v_b", x: 330, z: 4560, height: 420, sway: 1.6, phase: 0.9 },
];
const RISING = [GOAL, ...OTHERS];
// Farthest first, so nearer plants are drawn over farther ones.
const FAR_TO_NEAR = [...RISING].sort((a, b) => b.z - a.z);

const FIRST_RISES = 2; // frames after the camera sets out
const BETWEEN_RISES = 6;
const RISE = 32; // frames a plant takes to stand up

// The camera closes on the great leaf by a share of the distance that is
// left on every frame: a small share at first, a larger one later. So the
// garden opens out evenly and the camera never lurches or stops; it is
// still moving when the leaf has swallowed the frame.
const FAR = 2050; // how far from the leaf the camera sets out
const INSIDE = 226; // this close, the frame lies wholly inside the leaf
const IN_BY = 7; // frames before the end at which the camera is that close
const SHARE_AT_START = 0.009;
const RAMP = 100; // frames over which the share grows
const LENGTH = GARDEN_ENDS - TRAVEL_STARTS;
// The share of the distance closed per frame once the ramp is over. The
// baths go on from the last frame of the garden at this same pace.
export const LEAF_PACE =
  (Math.log(FAR / INSIDE) - (SHARE_AT_START * RAMP) / 2) /
  (RAMP / 2 + LENGTH - IN_BY - RAMP);

const distanceLeft = (frame: number) => {
  const ramp = Math.min(frame / RAMP, 1);
  const grown = RAMP * (ramp ** 3 - ramp ** 4 / 2) + Math.max(frame - RAMP, 0);
  return (
    FAR *
    Math.exp(-SHARE_AT_START * frame - (LEAF_PACE - SHARE_AT_START) * grown)
  );
};

// The point of the leaf the camera makes for, above the notch where the stem
// joins: across and down the leaf as shares of its width and height.
const AIM = { across: 0.5, down: 0.36 };
const goalAcross = garden.f2v.box[2] - garden.f2v.box[0];
const goalDown = garden.f2v.box[3] - garden.f2v.box[1];
const goalWidth = (GOAL.height * garden.f2v.width) / garden.f2v.height;
const AIM_X =
  GOAL.x +
  ((garden.f2v_leaf.box[0] -
    garden.f2v.box[0] +
    AIM.across * (garden.f2v_leaf.box[2] - garden.f2v_leaf.box[0])) /
    goalAcross -
    garden.f2v.foot) *
    goalWidth;
const AIM_HEIGHT =
  GOAL.height *
  (1 -
    (garden.f2v_leaf.box[1] -
      garden.f2v.box[1] +
      AIM.down * (garden.f2v_leaf.box[3] - garden.f2v_leaf.box[1])) /
      goalDown);

type Camera = { x: number; z: number; eye: number; turned: number };

// Where the camera is: on the middle line and at standing height at first,
// then drawn over and up until it looks straight at the aim point.
const cameraAt = (frame: number): Camera => {
  const left = distanceLeft(frame);
  const way = Math.log(FAR / left) / Math.log(FAR / INSIDE);
  const turned = Easing.inOut(Easing.sin)(Math.min(way / 0.8, 1));
  const level = AIM_HEIGHT + ((HEIGHT / 2 - HORIZON) * left) / FOCAL;
  return {
    x: AIM_X * turned,
    z: GOAL.z - left,
    eye: EYE + (level - EYE) * turned,
    turned,
  };
};

// Where a plant shows in the frame for a given camera position.
const place = (plant: Standing, camera: Camera) => {
  const layer = garden[plant.name];
  const depth = plant.z - camera.z;
  const scale = FOCAL / depth;
  const height = plant.height * scale;
  const width = (height * layer.width) / layer.height;
  const foot = plant.flip ? 1 - layer.foot : layer.foot;
  const footX = WIDTH / 2 + (plant.x - camera.x) * scale;
  const ground = HORIZON + camera.eye * scale;
  return {
    depth,
    scale,
    width,
    height,
    foot,
    footX,
    ground,
    left: footX - foot * width,
    top: ground - height,
  };
};

const swayOf = (plant: Standing, frame: number) =>
  Math.sin((frame / FPS) * Math.PI * 0.7 + plant.phase) * plant.sway;

const Grove: React.FC<{ frame: number }> = ({ frame }) => {
  const camera = cameraAt(frame);
  const way = Math.log(FAR / distanceLeft(frame)) / Math.log(FAR / INSIDE);

  return (
    <AbsoluteFill style={{ backgroundColor: "#d6c7b2" }}>
      <Vellum scale={1.02 + 0.1 * Math.min(way, 1)} />

      {FAR_TO_NEAR.map((plant) => {
        const at = place(plant, camera);
        const goal = plant === GOAL;
        // Past the lens, or wholly outside the frame: not drawn.
        if (!goal && at.depth < 170) {
          return null;
        }
        if (at.left > WIDTH + 80 || at.left + at.width < -80) {
          return null;
        }

        // Plants stand up one after another while the camera comes on.
        const rises = FIRST_RISES + RISING.indexOf(plant) * BETWEEN_RISES;
        if (frame < rises) {
          return null;
        }
        const stand = interpolate(frame, [rises, rises + RISE], [88, 0], {
          ...CLAMP,
          easing: Easing.out(Easing.back(1.25)),
        });
        const settled = interpolate(
          frame,
          [rises + 4, rises + RISE - 6],
          [0, 1],
          CLAMP,
        );

        // The great leaf holds still as the camera comes close, and stays
        // sharp: the camera is looking at it. The plants it passes go soft.
        const still = goal ? 1 - camera.turned : 1;
        const sway = swayOf(plant, frame) * still;
        const blur = goal
          ? 0
          : interpolate(at.depth, [260, 760], [15, 0], CLAMP);
        const passing = goal
          ? 1
          : interpolate(at.depth, [170, 330], [0, 1], CLAMP);
        const haze = interpolate(at.depth, [1500, 3800], [1, 0.74], CLAMP);
        const shadow = interpolate(at.scale, [2, 3.2], [0.3, 0], CLAMP);
        const layer = garden[plant.name];

        return (
          <React.Fragment key={plant.name}>
            <div
              style={{
                position: "absolute",
                left: at.footX - at.width * 0.42,
                top: at.ground - at.width * 0.05,
                width: at.width * 0.84,
                height: at.width * 0.1,
                borderRadius: "50%",
                background: `radial-gradient(ellipse at 50% 50%, rgba(${SHADOW}, 0.34) 0%, rgba(${SHADOW}, 0) 70%)`,
                opacity: settled * passing,
              }}
            />
            <div
              style={{
                position: "absolute",
                left: at.left,
                top: at.top,
                width: at.width,
                height: at.height,
                transformOrigin: `${at.foot * 100}% 100%`,
                transform: `perspective(1600px) rotateX(${stand}deg) rotate(${sway}deg)`,
                opacity: passing * haze,
                filter:
                  [
                    blur > 0.2 ? `blur(${blur}px)` : "",
                    shadow > 0
                      ? `drop-shadow(${7 * at.scale}px ${5 * at.scale}px ${5 * at.scale}px rgba(${SHADOW}, ${shadow}))`
                      : "",
                  ]
                    .join(" ")
                    .trim() || undefined,
              }}
            >
              <Img
                src={staticFile(layer.file)}
                style={{
                  width: "100%",
                  height: "100%",
                  transform: plant.flip ? "scaleX(-1)" : undefined,
                }}
              />
            </div>
            {goal ? (
              <GreatLeaf
                plant={at}
                sway={sway}
                shows={interpolate(at.scale, [1.2, 1.6], [0, 1], CLAMP)}
              />
            ) : null}
          </React.Fragment>
        );
      })}
      <Vignette />
    </AbsoluteFill>
  );
};

// The round leaf of the plant the camera makes for, cut larger than the
// rest of the plant so that it stays sharp when it fills the frame. It lies
// exactly over the leaf on the plant.
const GreatLeaf: React.FC<{
  plant: ReturnType<typeof place>;
  sway: number;
  shows: number;
}> = ({ plant, sway, shows }) => {
  if (shows <= 0) {
    return null;
  }
  const layer = garden.f2v_leaf;
  const width = (plant.width * (layer.box[2] - layer.box[0])) / goalAcross;
  const height = (width * layer.height) / layer.width;
  const left =
    plant.left +
    (plant.width * (layer.box[0] - garden.f2v.box[0])) / goalAcross;
  const top =
    plant.top + (plant.height * (layer.box[1] - garden.f2v.box[1])) / goalDown;
  return (
    <Img
      src={staticFile(layer.file)}
      style={{
        position: "absolute",
        left,
        top,
        width,
        height,
        opacity: shows,
        // The leaf turns about the plant's foot, like the plant it belongs to.
        transformOrigin: `${((plant.footX - left) / width) * 100}% ${((plant.ground - top) / height) * 100}%`,
        transform: `rotate(${sway}deg)`,
      }}
    />
  );
};

// ---------------------------------------------------------------------------

export const Garden: React.FC = () => {
  const frame = useCurrentFrame();
  // The page dissolves into the garden: its writing fades from the vellum
  // while the first plants are already standing up behind it.
  const page = interpolate(frame, [PAGE_FADES, PAGE_ENDS], [1, 0], {
    ...CLAMP,
    easing: Easing.inOut(Easing.quad),
  });
  return (
    <AbsoluteFill style={{ backgroundColor: "#d6c7b2" }}>
      {frame >= TRAVEL_STARTS ? <Grove frame={frame - TRAVEL_STARTS} /> : null}
      {page > 0 ? (
        <AbsoluteFill style={{ opacity: page }}>
          <Page frame={frame} />
          <Vignette />
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
