import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  random,
  staticFile,
  useCurrentFrame,
} from "remotion";
import garden from "./garden.manifest.json";
import plates from "./plate.manifest.json";
import { FPS, HEIGHT, SCENES, WIDTH } from "./timing";

// The garden: a page, then a field. Frames count from the start of the scene.
//   0 -  76  The page: a real page; its plant lifts slowly off the vellum.
//  76 - 150  The page dissolves slowly into a wide field of plants, seen from
//            above. The field is already there, every plant standing in the
//            ground, and the camera is already on its way in.
// 150 - 276  The camera comes down into the field at a walking pace, among
//            the plants, toward the one with the great round leaf and into
//            the leaf itself. Only the last frames hold nothing but green.
const PAGE_HOLDS = 76;
const PAGE_ENDS = 150;
const TRAVEL_STARTS = PAGE_HOLDS;
export const GARDEN_ENDS = SCENES[0].to - SCENES[0].from;

const CLAMP = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;
const SHADOW = "70, 48, 20";
// The colour far things fade toward: the bare page.
const PAGE_COLOUR = [211, 196, 184];

type Layer = {
  file: string;
  smaller: string[];
  width: number;
  height: number;
  foot: number;
  ground: number;
  box: number[];
};
type LayerName = keyof typeof garden;
const LAYERS: Record<LayerName, Layer> = garden;

const Vellum: React.FC<{ scale: number; down?: number }> = ({
  scale,
  down = 0,
}) => (
  <AbsoluteFill
    style={{
      transform: `translateY(${down}px) scale(${scale})`,
      transformOrigin: "50% 45%",
    }}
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
  const close = LAYERS.f9v_close;
  const whole = LAYERS.f9v;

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
  // It lifts toward the camera about the middle of what the frame shows of
  // it, so that it rises where it lies and does not slide up the page.
  const middleDown =
    ((Math.max(close.box[1], plate.box[1]) +
      Math.min(close.box[3], plate.box[3])) /
      2 -
      close.box[1]) /
    (close.box[3] - close.box[1]);

  const push = interpolate(frame, [0, PAGE_ENDS], [1, 1.1]);
  const lift = interpolate(frame, [20, 84], [0, 1], {
    ...CLAMP,
    easing: Easing.inOut(Easing.cubic),
  });
  // Half a degree either way, once over in rather more than three seconds:
  // the whole cut-out leans as one sheet and comes slowly back.
  const sway = lift * 0.5 * Math.sin((frame / FPS) * Math.PI * 0.6 + 0.4);

  return (
    <AbsoluteFill
      style={{ transform: `scale(${push})`, transformOrigin: "62% 42%" }}
    >
      <Img
        src={staticFile(plate.file)}
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />
      <div
        style={{
          position: "absolute",
          left,
          top,
          width,
          height,
          transformOrigin: `50% ${middleDown * 100}%`,
          transform: `translate(${-5 * lift}px, ${-9 * lift}px) scale(${1 + 0.03 * lift})`,
        }}
      >
        <Img
          src={staticFile(close.file)}
          style={{
            width: "100%",
            height: "100%",
            transformOrigin: `${footAcross * 100}% ${footDown * 100}%`,
            transform: `rotate(${sway}deg)`,
            filter: `drop-shadow(${12 * lift}px ${16 * lift}px ${1 + 9 * lift}px rgba(${SHADOW}, ${0.42 * lift}))`,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------------
// The field
// ---------------------------------------------------------------------------

// A plant standing in the field. x is how far it stands to the right of the
// middle, z how far into the field from where the camera sets out, height
// how tall it stands above the ground. All three are in frame pixels as seen
// from FOCAL away.
type Standing = {
  name: LayerName;
  x: number;
  z: number;
  height: number;
  flip: boolean;
  sway: number;
  phase: number;
};

const FOCAL = 1100; // a plant this far from the camera shows at its own size

// The camera flies straight at the great leaf, from above the field and far
// back, at a walking pace that quickens a little. It never slows down, so
// the leaf fills the frame only for the last moments.
const LENGTH = GARDEN_ENDS - TRAVEL_STARTS;
const FAR = 3300; // how far from the leaf the camera sets out
const INSIDE = 226; // this close, the frame lies wholly inside the leaf
const IN_BY = 2; // frames before the end at which the camera is that close
const SLOW = 0.75; // its pace at the start, as a share of its mean pace
const QUICKENS = 2;
const gone = (share: number) => SLOW * share + (1 - SLOW) * share ** QUICKENS;
const distanceLeft = (frame: number) =>
  FAR - (FAR - INSIDE) * gone(frame / (LENGTH - IN_BY));
// The share of the distance left that the camera closes on its last frame.
// The baths go on from the last frame of the garden at this pace.
export const LEAF_PACE =
  (distanceLeft(LENGTH - 2) - distanceLeft(LENGTH - 1)) /
  distanceLeft(LENGTH - 1);
// How far below the horizon the leaf shows, in pixels. This is the slope the
// camera comes down: steep at first, when it looks over the whole field,
// and flatter at the end, when it is down among the plants.
const LOOKS_DOWN = { from: 290, to: 140 };

// The plant the camera is making for.
const GOAL: Standing = {
  name: "f2v",
  x: 20,
  z: FAR,
  height: 885,
  flip: false,
  sway: 1.1,
  phase: 4.0,
};

// The point of the leaf the camera makes for, above the notch where the stem
// joins: across and down the leaf as shares of its width and height.
const AIM = { across: 0.5, down: 0.36 };
const goalBox = LAYERS.f2v.box;
const leafBox = LAYERS.f2v_leaf.box;
const goalAcross = goalBox[2] - goalBox[0];
const goalDown = goalBox[3] - goalBox[1];
const goalTall = GOAL.height / LAYERS.f2v.ground;
const goalWidth = (goalTall * LAYERS.f2v.width) / LAYERS.f2v.height;
const AIM_X =
  GOAL.x +
  ((leafBox[0] - goalBox[0] + AIM.across * (leafBox[2] - leafBox[0])) /
    goalAcross -
    LAYERS.f2v.foot) *
    goalWidth;
const AIM_HEIGHT =
  goalTall *
  (LAYERS.f2v.ground -
    (leafBox[1] - goalBox[1] + AIM.down * (leafBox[3] - leafBox[1])) /
      goalDown);

type Camera = { x: number; z: number; eye: number; horizon: number };

// Where the camera is. It keeps the leaf in the middle of the frame all the
// way: `eye` is its height above the ground, and `horizon` how far down the
// frame the ground runs out, which falls as the camera levels off.
const cameraAt = (frame: number): Camera => {
  const left = distanceLeft(frame);
  const down = interpolate(
    frame,
    [0, LENGTH - IN_BY],
    [LOOKS_DOWN.from, LOOKS_DOWN.to],
    { ...CLAMP, easing: Easing.inOut(Easing.sin) },
  );
  return {
    x: AIM_X,
    z: FAR - left,
    eye: AIM_HEIGHT + (down * left) / FOCAL,
    horizon: HEIGHT / 2 - down,
  };
};

// The kinds of plant in the field. `tall` is how high a kind stands, from
// the smallest to the largest of its sort. A kind marked `rough` has stems
// too faint to cut cleanly, and stands only where the camera does not come
// close. A kind marked `low` is ground cover: it also grows on the camera's
// own way, where the camera passes over it.
type Kind = {
  name: LayerName;
  tall: [number, number];
  rough?: boolean;
  low?: boolean;
};
const KINDS: Kind[] = [
  { name: "f93r", tall: [760, 900] },
  { name: "f9v", tall: [700, 860] },
  { name: "f40v", tall: [720, 880] },
  { name: "f17r", tall: [680, 820] },
  { name: "f55v", tall: [800, 950] },
  { name: "f56v", tall: [780, 940] },
  { name: "f87v", tall: [600, 740] },
  { name: "f47v", tall: [600, 740] },
  { name: "f14v", tall: [640, 780] },
  { name: "f38v", tall: [920, 1100] },
  { name: "f25v", tall: [560, 700] },
  { name: "f46v", tall: [500, 640] },
  { name: "f6v", tall: [700, 860] },
  { name: "f33v", tall: [700, 850] },
  { name: "f34v", tall: [480, 600] },
  { name: "f13r", tall: [500, 640] },
  { name: "f11v", tall: [400, 540], low: true },
  { name: "f39r", tall: [280, 380], low: true },
  { name: "f31v", tall: [280, 400], low: true },
  { name: "f40v_b", tall: [190, 280], low: true },
  { name: "f16v", tall: [700, 860], rough: true },
  { name: "f3r", tall: [650, 800], rough: true },
  { name: "f35v", tall: [720, 900], rough: true },
  { name: "f33r", tall: [600, 760], rough: true },
  { name: "f56r", tall: [650, 800], rough: true },
  { name: "f96r", tall: [600, 760], rough: true },
];
const LOW = KINDS.filter((kind) => kind.low);
const CLEAN = KINDS.filter((kind) => !kind.rough);

// The field is sown once, the same for every frame: a plant to each plot of
// a loose grid, pushed about so that no rows show. It reaches as far to each
// side as the camera can see from where it sets out, and as far ahead as
// anything can be made out. Plots are larger far off, and deeper more than
// wider, so that the far field is not crowded.
const FIELD = {
  from: 620,
  to: 13000,
  across: 300,
  deep: 235,
  widens: 9000,
  deepens: 4500,
};
const ROUGH_BEYOND = 760; // the rough kinds keep this far from the way
// Round the goal the ground is bare, and wider behind it than before it, so
// that the round leaf stands against the far field and not against a
// neighbour.
const CLEARING = { across: 430, before: 200, behind: 500, wider: 640 };
// No plant comes close to the lens. Either it stands clear of the camera's
// way, so that it leaves the frame at the side, or the camera passes well
// over it, so that it leaves at the bottom.
const LANE = 290; // the nearest it may reach to the camera's way
const UNDER = 230; // or how far below the camera it must stay
const AHEAD = 300; // the camera's height is taken this far before a plant

// The camera's flight, frame by frame, and from it how high the camera is
// when it comes to a place along its way.
const FLIGHT = Array.from({ length: LENGTH + 1 }, (_, frame) =>
  cameraAt(frame),
);
const eyeOver = (z: number) =>
  (FLIGHT.find((camera) => camera.z >= z - AHEAD) ?? FLIGHT[LENGTH]).eye;

const pick = <T,>(from: T[], seed: string) =>
  from[Math.floor(random(seed) * from.length) % from.length];
const TRIES = 6; // picks made to find a kind that no neighbour has

const sow = (): Standing[] => {
  const plants: Standing[] = [];
  // A kind for a plot, if it can be had one that no plant close by is of.
  const kindFor = (
    from: Kind[],
    x: number,
    z: number,
    wide: number,
    deep: number,
    seed: string,
  ) => {
    const taken = plants
      .filter(
        (other) =>
          Math.abs(other.x - x) < 1.9 * wide &&
          Math.abs(other.z - z) < 1.9 * deep,
      )
      .map((other) => other.name);
    for (let attempt = 0; attempt < TRIES; attempt++) {
      const kind = pick(from, `${seed}${attempt}`);
      if (!taken.includes(kind.name)) {
        return kind;
      }
    }
    return pick(from, seed);
  };
  const stand = (kind: Kind, x: number, z: number, seed: string) => {
    const [least, most] = kind.tall;
    return {
      name: kind.name,
      x,
      z,
      height: least + (most - least) * random(`${seed}h`),
      flip: random(`${seed}f`) < 0.5,
      sway: 0.6 + 1.1 * random(`${seed}s`),
      phase: 2 * Math.PI * random(`${seed}p`),
    };
  };
  // Whether a plant keeps clear of the lens all the way.
  const clear = (plant: Standing) => {
    if (plant.z > FAR) {
      return true;
    }
    const layer = LAYERS[plant.name];
    const across = ((plant.height / layer.ground) * layer.width) / layer.height;
    const foot = plant.flip ? 1 - layer.foot : layer.foot;
    const reach = plant.x < AIM_X ? (1 - foot) * across : foot * across;
    return (
      Math.abs(plant.x - AIM_X) - reach >= LANE ||
      plant.height <= eyeOver(plant.z) - UNDER
    );
  };
  // A plant of this kind if it keeps clear, else ground cover if that does.
  const plant = (
    kind: Kind,
    x: number,
    z: number,
    wide: number,
    deep: number,
    seed: string,
  ) => {
    const first = stand(kind, x, z, seed);
    if (clear(first)) {
      plants.push(first);
      return;
    }
    const lower = stand(
      kindFor(LOW, x, z, wide, deep, `${seed}v`),
      x,
      z,
      `${seed}v`,
    );
    if (clear(lower)) {
      plants.push(lower);
    }
  };
  let row = 0;
  for (let depth = FIELD.from; depth < FIELD.to; row++) {
    const wide = FIELD.across * (1 + depth / FIELD.widens);
    const deep = FIELD.deep * (1 + depth / FIELD.deepens);
    const reach = 0.92 * depth + 500;
    const plots = Math.ceil(reach / wide);
    for (let plot = -plots; plot <= plots; plot++) {
      const seed = `${row}:${plot}`;
      const x =
        (plot + (row % 2) / 2 + 0.84 * (random(`${seed}x`) - 0.5)) * wide;
      const z = depth + 0.84 * (random(`${seed}z`) - 0.5) * deep;
      const byGoal =
        z > FAR - CLEARING.before &&
        z < FAR + CLEARING.behind &&
        Math.abs(x - GOAL.x) < (z > FAR ? CLEARING.wider : CLEARING.across);
      if (byGoal || random(`${seed}e`) < 0.08) {
        continue;
      }
      plant(
        kindFor(
          Math.abs(x - AIM_X) < ROUGH_BEYOND ? CLEAN : KINDS,
          x,
          z,
          wide,
          deep,
          `${seed}k`,
        ),
        x,
        z,
        wide,
        deep,
        seed,
      );
      // Ground cover between the taller plants, in the nearer field.
      if (depth < FAR + 700 && random(`${seed}u`) < 0.6) {
        plant(
          pick(LOW, `${seed}l`),
          x + (0.3 + 0.4 * random(`${seed}a`)) * wide,
          z - (0.2 + 0.5 * random(`${seed}b`)) * deep,
          wide,
          deep,
          `${seed}low`,
        );
      }
    }
    depth += deep;
  }
  return plants;
};

// Farthest first, so nearer plants are drawn over farther ones.
const FAR_TO_NEAR = [GOAL, ...sow()].sort((a, b) => b.z - a.z);

// Where a plant shows in the frame for a given camera position. `height` is
// the whole layer, with the little of it that fades out under the ground.
const place = (plant: Standing, camera: Camera) => {
  const layer = LAYERS[plant.name];
  const depth = plant.z - camera.z;
  const scale = FOCAL / depth;
  const height = (plant.height / layer.ground) * scale;
  const width = (height * layer.width) / layer.height;
  const foot = plant.flip ? 1 - layer.foot : layer.foot;
  const footX = WIDTH / 2 + (plant.x - camera.x) * scale;
  const ground = camera.horizon + camera.eye * scale;
  return {
    depth,
    scale,
    width,
    height,
    foot,
    footX,
    ground,
    left: footX - foot * width,
    top: ground - layer.ground * height,
  };
};

const swayOf = (plant: Standing, frame: number) =>
  Math.sin((frame / FPS) * Math.PI * 0.7 + plant.phase) * plant.sway;

// The smallest saved copy of a layer that is still at least as large as the
// plant shows in the frame.
const copyFor = (layer: Layer, shown: number) =>
  layer.smaller.reduce(
    (file, copy, step) =>
      layer.height / 2 ** (step + 1) >= 1.1 * shown ? copy : file,
    layer.file,
  );

// Far things are paler: they take on the colour of the page. This is the
// share of that colour at a distance from the camera.
const HAZE = { from: 1500, to: 11000, most: 0.82, steps: 24 };
const hazeAt = (depth: number) =>
  HAZE.most *
  interpolate(depth, [HAZE.from, HAZE.to], [0, 1], {
    ...CLAMP,
    easing: Easing.poly(1.5),
  });
// The farthest plants thin out to nothing, so that the field has no edge.
const farShows = (depth: number) =>
  interpolate(depth, [0.8 * HAZE.to, HAZE.to], [1, 0], CLAMP);

// One filter for each step of haze: it mixes the page's colour into a plant
// and leaves the plant's outline as it is.
const Hazes: React.FC = () => (
  <svg width={0} height={0} style={{ position: "absolute" }}>
    <defs>
      {Array.from({ length: HAZE.steps }, (_, step) => {
        const share = ((step + 1) / HAZE.steps) * HAZE.most;
        const [red, green, blue] = PAGE_COLOUR.map(
          (part) => (share * part) / 255,
        );
        return (
          <filter
            key={step}
            id={`haze-${step + 1}`}
            colorInterpolationFilters="sRGB"
          >
            <feColorMatrix
              type="matrix"
              values={`${1 - share} 0 0 0 ${red}  0 ${1 - share} 0 0 ${green}  0 0 ${1 - share} 0 ${blue}  0 0 0 1 0`}
            />
          </filter>
        );
      })}
    </defs>
  </svg>
);

// ---------------------------------------------------------------------------
// The ground
// ---------------------------------------------------------------------------

// The ground is one flat sheet of green wash, seen at the camera's slant, and
// it passes under the camera as the camera goes. It is laid in stretches:
// each one farther off than the last, and laid with a copy of the wash that
// much smaller, so that the far ground does not glitter.
const STRETCHES = [
  { from: 300, to: 1100, coarse: 1 },
  { from: 1100, to: 2200, coarse: 2 },
  { from: 2200, to: 4400, coarse: 4 },
  { from: 4400, to: 8800, coarse: 8 },
  { from: 8800, to: 11000, coarse: 16 },
].map((stretch, step) => {
  // A stretch reaches a little past the next one's near edge, so that no
  // gap opens between them, and as far to each side as the frame shows.
  const reach = 1.03 * stretch.to;
  const half = 0.9 * reach + 250;
  // The wash repeats every `side` pixels of its copy. One more tile each
  // way than fills the stretch, because the tiles slide under the camera.
  const side = plates.ground.side / stretch.coarse;
  const across = (2 * half) / stretch.coarse;
  const down = (reach - stretch.from) / stretch.coarse;
  return {
    ...stretch,
    reach,
    half,
    side,
    across,
    down,
    file: [plates.ground.file, ...plates.ground.smaller][step],
    columns: Math.ceil(across / side) + 1,
    rows: Math.ceil(down / side) + 1,
  };
});
const TILE = plates.ground.side;

const wrap = (value: number, by: number) => ((value % by) + by) % by;

// How much of the ground shows at a distance: most of it close by, where it
// is a thin wash on the page, and less and less of it far off.
const WASH = 0.8;
const groundShows = (depth: number) => WASH * (1 - hazeAt(depth) / HAZE.most);

const Ground: React.FC<{ camera: Camera }> = ({ camera }) => {
  // The ground thins toward the horizon, where the bare page shows through.
  const stops = [1e6, 11000, 9500, 8000, 6500, 5200, 4000, 3000, 2200, 1500]
    .map(
      (depth) =>
        `rgba(0, 0, 0, ${groundShows(depth).toFixed(3)}) ${(camera.horizon + (camera.eye * FOCAL) / depth).toFixed(1)}px`,
    )
    .join(", ");
  const thins = `linear-gradient(to bottom, ${stops})`;
  return (
    <AbsoluteFill style={{ maskImage: thins, WebkitMaskImage: thins }}>
      <AbsoluteFill
        style={{
          perspective: FOCAL,
          perspectiveOrigin: `${WIDTH / 2}px ${camera.horizon}px`,
        }}
      >
        {STRETCHES.map((stretch) => {
          // Where the first tile lies in the stretch: the wash is fixed to
          // the ground, so it shifts as the camera moves.
          const left = -wrap(camera.x - stretch.half, TILE) / stretch.coarse;
          const top =
            wrap(camera.z + stretch.reach, TILE) / stretch.coarse -
            stretch.side;
          return (
            <div
              key={stretch.from}
              style={{
                position: "absolute",
                left: WIDTH / 2 - stretch.across / 2,
                top: camera.horizon + camera.eye - stretch.down,
                width: stretch.across,
                height: stretch.down,
                overflow: "hidden",
                transformOrigin: "50% 100%",
                transform: `translateZ(${FOCAL - stretch.from}px) rotateX(90deg) scale(${stretch.coarse})`,
              }}
            >
              {Array.from(
                { length: stretch.columns * stretch.rows },
                (_, tile) => (
                  <Img
                    key={tile}
                    src={staticFile(stretch.file)}
                    style={{
                      position: "absolute",
                      left: left + (tile % stretch.columns) * stretch.side,
                      top:
                        top + Math.floor(tile / stretch.columns) * stretch.side,
                      // A pixel over, so that no line shows between tiles.
                      width: stretch.side + 1,
                      height: stretch.side + 1,
                      maxWidth: "none",
                    }}
                  />
                ),
              )}
            </div>
          );
        })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------------

const Grove: React.FC<{ frame: number }> = ({ frame }) => {
  const camera = cameraAt(frame);
  const share = Math.min(frame / LENGTH, 1);

  const seen = FAR_TO_NEAR.map((plant) => ({
    plant,
    at: place(plant, camera),
  })).filter(({ plant, at }) => {
    // Past the lens, too far to make out, or outside the frame: not drawn.
    if (plant !== GOAL && (at.depth < 170 || at.depth > HAZE.to)) {
      return false;
    }
    return (
      at.left < WIDTH + 80 && at.left + at.width > -80 && at.top < HEIGHT + 40
    );
  });

  return (
    <AbsoluteFill style={{ backgroundColor: "#d6c7b2" }}>
      <Vellum
        scale={1.3 + 0.08 * share}
        down={camera.horizon - (HEIGHT / 2 - LOOKS_DOWN.to)}
      />
      <Hazes />
      <Ground camera={camera} />

      {/* Every plant darkens the ground it stands in. */}
      {seen.map(({ plant, at }) => {
        const shows =
          groundShows(at.depth) *
          interpolate(at.depth, [170, 330], [0, 1], CLAMP);
        const across = 0.56 * at.width;
        const down = Math.max((across * camera.eye) / at.depth, 1.5);
        const middle = at.footX + 0.5 * (0.5 - at.foot) * at.width;
        return (
          <div
            key={`${plant.name}${plant.x}`}
            style={{
              position: "absolute",
              left: middle - across + 0.1 * at.width,
              top: at.ground - down,
              width: 2 * across,
              height: 2 * down,
              borderRadius: "50%",
              background: `radial-gradient(ellipse at 50% 50%, rgba(${SHADE}, 0.5) 0%, rgba(${SHADE}, 0.26) 40%, rgba(${SHADE}, 0) 70%)`,
              opacity: shows,
            }}
          />
        );
      })}

      {seen.map(({ plant, at }) => {
        const goal = plant === GOAL;
        const layer = LAYERS[plant.name];
        // The great leaf holds still as the camera comes close, and stays
        // sharp: the camera is looking at it. The plants it passes go soft.
        const still = goal
          ? interpolate(at.depth, [600, 1500], [0, 1], CLAMP)
          : 1;
        const sway = swayOf(plant, frame) * still;
        const blur = goal
          ? 0
          : interpolate(at.depth, [260, 700], [10, 0], CLAMP);
        const passing = goal
          ? 1
          : interpolate(at.depth, [170, 330], [0, 1], CLAMP) *
            farShows(at.depth);
        const haze = Math.round((hazeAt(at.depth) / HAZE.most) * HAZE.steps);
        const filter = [
          haze > 0 ? `url(#haze-${haze})` : "",
          blur > 0.2 ? `blur(${blur.toFixed(1)}px)` : "",
        ]
          .join(" ")
          .trim();

        return (
          <React.Fragment key={`${plant.name}${plant.x}`}>
            <Img
              src={staticFile(copyFor(layer, at.height))}
              style={{
                position: "absolute",
                left: at.left,
                top: at.top,
                width: at.width,
                height: at.height,
                maxWidth: "none",
                transformOrigin: `${at.foot * 100}% ${layer.ground * 100}%`,
                transform: `rotate(${sway}deg)${plant.flip ? " scaleX(-1)" : ""}`,
                opacity: passing,
                filter: filter || undefined,
              }}
            />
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

// The shade a plant casts on the ground: the wash's own green, darker.
const SHADE = "44, 58, 36";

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
  const layer = LAYERS.f2v_leaf;
  const width = (plant.width * (leafBox[2] - leafBox[0])) / goalAcross;
  const height = (width * layer.height) / layer.width;
  const left =
    plant.left + (plant.width * (leafBox[0] - goalBox[0])) / goalAcross;
  const top = plant.top + (plant.height * (leafBox[1] - goalBox[1])) / goalDown;
  return (
    <Img
      src={staticFile(layer.file)}
      style={{
        position: "absolute",
        left,
        top,
        width,
        height,
        maxWidth: "none",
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
  // The page dissolves into the field: its writing fades from the vellum
  // and the field, which is there already, comes through.
  const page = interpolate(frame, [PAGE_HOLDS, PAGE_ENDS], [1, 0], {
    ...CLAMP,
    easing: Easing.inOut(Easing.sin),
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
