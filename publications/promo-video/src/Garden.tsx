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
import { FPS, HEIGHT, WIDTH } from "./timing";

// The garden, in three shots. Frames count from the start of the scene.
//   0 -  78  The page: a real page; its plant lifts slowly off the vellum.
//            Over the last second the page dissolves into the garden.
//  50 - 198  The avenue: the camera drifts down a row of plants, which stand
//            up as cut-outs one after another as it comes.
// 198 - 240  The leaf: the great round leaf at the end of the row swings up
//            and fills the frame.
const PAGE_FADES = 50;
const PAGE_ENDS = 78;
const AVENUE_STARTS = PAGE_FADES;
const LEAF_STARTS = 198;
export const GARDEN_ENDS = 240;

const CLAMP = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;
const SHADOW = "70, 48, 20";

type LayerName = keyof typeof garden;

// Cut-outs hold each pose for two frames; the camera moves on every frame.
const onTwos = (frame: number) => Math.floor(frame / 2) * 2;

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
  const sway =
    lift * 0.9 * Math.sin((onTwos(frame) / FPS) * Math.PI * 1.6 + 0.4);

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
// The avenue
// ---------------------------------------------------------------------------

// A plant standing in the garden. x is how far it stands to the right of the
// camera's path, z how far down the path, height how tall it is. All three
// are in frame pixels as seen from FOCAL away.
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
const EYE = 400; // how high the camera is above the ground
const SETS_OUT = 1650; // where on the path the camera starts
const ARRIVES = 2700; // and where it comes to rest, in front of the last plant

// Plants stand up one after another: first the one at the end of the row,
// which the camera is making for, then the others from the nearest on.
const FIRST_RISES = 2; // frames after the avenue starts
const BETWEEN_RISES = 9;
const RISE = 32; // frames a plant takes to stand up

const AVENUE: Standing[] = [
  { name: "f46v", x: -640, z: 2650, height: 520, sway: 1.1, phase: 0.5 },
  { name: "f34v", x: 700, z: 2730, height: 520, sway: 0.9, phase: 3.7 },
  { name: "f16v", x: -540, z: 2880, height: 700, sway: 1.7, phase: 2.2 },
  { name: "f6v", x: 560, z: 2960, height: 720, sway: 1.5, phase: 5.1 },
  { name: "f9v", x: -860, z: 3150, height: 760, sway: 2.0, phase: 0.8 },
  { name: "f56r", x: 880, z: 3230, height: 700, sway: 1.6, phase: 4.3 },
  { name: "f3r", x: -460, z: 3450, height: 640, sway: 1.5, phase: 5.2 },
  { name: "f40v", x: 480, z: 3500, height: 700, sway: 1.2, phase: 2.7 },
  { name: "f17r", x: -1180, z: 3560, height: 700, sway: 1.8, phase: 1.5 },
  { name: "f93r", x: 1200, z: 3620, height: 720, sway: 1.3, phase: 3.1 },
  { name: "f2v", x: 20, z: 3700, height: 900, sway: 1.1, phase: 4.0 },
  { name: "f33r", x: -900, z: 3950, height: 680, sway: 1.2, phase: 5.8 },
  { name: "f40v_b", x: 760, z: 4000, height: 420, sway: 1.6, phase: 0.9 },
  { name: "f25v", x: 1000, z: 4080, height: 700, sway: 1.4, phase: 1.3 },
  { name: "f11v", x: -700, z: 4100, height: 560, sway: 0.8, phase: 1.9 },
];

// Farthest first, so nearer plants are drawn over farther ones.
const FAR_TO_NEAR = [...AVENUE].sort((a, b) => b.z - a.z);
const END_OF_ROW = AVENUE.find((plant) => plant.name === "f2v") as Standing;
const RISING = [
  END_OF_ROW,
  ...AVENUE.filter((plant) => plant !== END_OF_ROW).sort((a, b) => a.z - b.z),
];

// Where a plant shows in the frame for a given camera position.
const place = (plant: Standing, cameraX: number, cameraZ: number) => {
  const layer = garden[plant.name];
  const depth = plant.z - cameraZ;
  const scale = FOCAL / depth;
  const height = plant.height * scale;
  const width = (height * layer.width) / layer.height;
  const foot = plant.flip ? 1 - layer.foot : layer.foot;
  const footX = WIDTH / 2 + (plant.x - cameraX) * scale;
  const ground = HORIZON + EYE * scale;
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

// The camera's pace: steady for three quarters of the way, then slowing to
// a stop. It is already moving on the first frame.
const SLOWS_FROM = 0.75;
const steadyThenSlow = (t: number) => {
  const speed = 1 / (SLOWS_FROM + (1 - SLOWS_FROM) / 2);
  if (t <= SLOWS_FROM) {
    return speed * t;
  }
  const into = t - SLOWS_FROM;
  return speed * (SLOWS_FROM + into - (into * into) / (2 * (1 - SLOWS_FROM)));
};

const swayOf = (plant: Standing, frame: number) =>
  Math.sin((onTwos(frame) / FPS) * Math.PI * 0.7 + plant.phase) * plant.sway;

const Avenue: React.FC<{ frame: number }> = ({ frame }) => {
  const length = GARDEN_ENDS - AVENUE_STARTS;
  const along = interpolate(frame, [0, length - 1], [0, 1], {
    ...CLAMP,
    easing: steadyThenSlow,
  });
  const cameraZ = SETS_OUT + (ARRIVES - SETS_OUT) * along;
  const cameraX = 30 * Math.sin(along * Math.PI * 1.5);

  const leaf = interpolate(
    frame,
    [LEAF_STARTS - AVENUE_STARTS, GARDEN_ENDS - AVENUE_STARTS - 3],
    [0, 1],
    { ...CLAMP, easing: Easing.in(Easing.quad) },
  );

  return (
    <AbsoluteFill style={{ backgroundColor: "#d6c7b2" }}>
      <Vellum scale={1.02 + 0.08 * along} />

      {FAR_TO_NEAR.map((plant) => {
        const at = place(plant, cameraX, cameraZ);
        // Past the lens, or wholly outside the frame: not drawn.
        if (at.depth < 170) {
          return null;
        }
        if (at.left > WIDTH + 80 || at.left + at.width < -80) {
          return null;
        }

        // Plants stand up one after another while the camera drifts on
        // toward them.
        const turn = RISING.indexOf(plant);
        const rises = FIRST_RISES + turn * BETWEEN_RISES;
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

        const still = plant === END_OF_ROW ? 1 - leaf : 1;
        const sway = swayOf(plant, frame) * still;
        const blur = interpolate(at.depth, [260, 760], [15, 0], CLAMP);
        const passing = interpolate(at.depth, [170, 330], [0, 1], CLAMP);
        const haze = interpolate(at.depth, [1500, 3800], [1, 0.74], CLAMP);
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
                filter: `${blur > 0.2 ? `blur(${blur}px) ` : ""}drop-shadow(${7 * at.scale}px ${5 * at.scale}px ${5 * at.scale}px rgba(${SHADOW}, 0.3))`,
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
          </React.Fragment>
        );
      })}

      {leaf > 0 ? (
        <GreatLeaf
          swing={leaf}
          plant={place(END_OF_ROW, cameraX, cameraZ)}
          sway={swayOf(END_OF_ROW, frame) * (1 - leaf)}
        />
      ) : null}
      <Vignette />
    </AbsoluteFill>
  );
};

// The round leaf of the plant at the end of the row, as a layer of its own.
// It starts exactly over the leaf on the plant and grows until the frame
// holds nothing else.
const GreatLeaf: React.FC<{
  swing: number;
  plant: ReturnType<typeof place>;
  sway: number;
}> = ({ swing, plant, sway }) => {
  const whole = garden.f2v;
  const layer = garden.f2v_leaf;
  const across = whole.box[2] - whole.box[0];
  const down = whole.box[3] - whole.box[1];

  // At rest: where the leaf is on the plant.
  const restWidth = (plant.width * (layer.box[2] - layer.box[0])) / across;
  const restLeft =
    plant.left + (plant.width * (layer.box[0] - whole.box[0])) / across;
  const restTop =
    plant.top + (plant.height * (layer.box[1] - whole.box[1])) / down;

  // At the end: wide enough that the frame sits inside the leaf, above the
  // notch where the stem joins.
  const shape = layer.height / layer.width;
  const fullWidth = 3500;
  const fullLeft = WIDTH / 2 - fullWidth / 2;
  const fullTop = HEIGHT / 2 - 0.38 * fullWidth * shape;

  // Growing by equal ratios looks like a steady approach.
  const width = restWidth * Math.pow(fullWidth / restWidth, swing);
  const grown = (width - restWidth) / (fullWidth - restWidth);
  const left = restLeft + (fullLeft - restLeft) * grown;
  const top = restTop + (fullTop - restTop) * grown;
  const height = width * shape;

  // The leaf turns about the plant's foot, like the plant it belongs to.
  const footAcross = (plant.footX - left) / width;
  const footDown = (plant.ground - top) / height;
  const turn = sway - 7 * Math.sin(Math.PI * swing) * (1 - grown);

  return (
    <Img
      src={staticFile(layer.file)}
      style={{
        position: "absolute",
        left,
        top,
        width,
        height,
        transformOrigin: `${footAcross * 100}% ${footDown * 100}%`,
        transform: `rotate(${turn}deg)`,
        filter: `drop-shadow(${10 + 30 * grown}px ${8 + 24 * grown}px ${6 + 20 * grown}px rgba(${SHADOW}, 0.35))`,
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
      {frame >= AVENUE_STARTS ? <Avenue frame={frame - AVENUE_STARTS} /> : null}
      {page > 0 ? (
        <AbsoluteFill style={{ opacity: page }}>
          <Page frame={frame} />
          <Vignette />
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
