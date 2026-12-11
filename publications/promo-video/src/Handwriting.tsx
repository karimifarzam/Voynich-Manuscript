import React, { useMemo } from "react";
import title from "./title.manifest.json";
import { HEIGHT, WIDTH } from "./timing";

// The title, written on the page by hand.
//
// scripts/build_title.py gives, for each letter of the title, its outline in
// the font and the way the pen went through it: stroke by stroke, the points
// its middle passed and how hard it was pressed at each. The ink of a letter
// is its outline. What shows of it at any moment is the part the nib has
// passed over, so the ink appears under the pen, in the order and the
// direction the letter is written in, and its end has the shape of the nib.
// A stroke is darker while it is wet, and dries in a third of a second.
//
// Lengths are in the font's units, a thousand to the height of the type,
// with y upward from the line the letters stand on.

type Glyph = {
  name: string;
  x: number;
  y: number;
  outline: string;
  nibAngle: number;
  strokes: number[][];
};
type Line = { text: string; advance: number; glyphs: Glyph[] };
type Point = [number, number];

const LINES: Line[] = title.lines;
const [NIB_WIDE, NIB_THICK] = title.nib;
// The nib is taken this much larger than it is, so that the uneven edge the
// font gives the ink is not shaved off.
const SPARE = 5;
// The nib's outline, as this many points.
const ROUND = 14;

// How the time of a line is shared out. Time is counted in units of the
// pen's way. Setting the pen down costs as much as SET_DOWN units of
// writing. Lifting it costs LIFT, and carrying it through the air to the
// next stroke IN_AIR for each unit of the way.
const SET_DOWN = 70;
const LIFT = 60;
const IN_AIR = 0.4;
// Within a stroke the pen sets off and arrives a little slower than it
// travels: this share of its pace is eased.
const EASED = 0.5;

// The nib set down at a point, pressed so hard.
const dab = (x: number, y: number, pressed: number, angle: number): Point[] => {
  const wide = NIB_WIDE * pressed + SPARE;
  const thick = NIB_THICK * pressed + SPARE;
  const cos = Math.cos((angle * Math.PI) / 180);
  const sin = Math.sin((angle * Math.PI) / 180);
  const points: Point[] = [];
  for (let place = 0; place < ROUND; place++) {
    const turn = (2 * Math.PI * place) / ROUND;
    const across = wide * Math.cos(turn);
    const up = thick * Math.sin(turn);
    points.push([x + across * cos - up * sin, y + across * sin + up * cos]);
  }
  return points;
};

// The outline of everything between two dabs: what the nib covers as it
// goes from one to the other. Always drawn the same way round, so that many
// of them laid together make one shape.
const between = (first: Point[], second: Point[]): string => {
  const points = [...first, ...second].sort(
    (a, b) => a[0] - b[0] || a[1] - b[1],
  );
  const turns = (o: Point, a: Point, b: Point) =>
    (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lower: Point[] = [];
  for (const point of points) {
    while (
      lower.length >= 2 &&
      turns(lower[lower.length - 2], lower[lower.length - 1], point) <= 0
    ) {
      lower.pop();
    }
    lower.push(point);
  }
  const upper: Point[] = [];
  for (const point of [...points].reverse()) {
    while (
      upper.length >= 2 &&
      turns(upper[upper.length - 2], upper[upper.length - 1], point) <= 0
    ) {
      upper.pop();
    }
    upper.push(point);
  }
  const round = [...lower.slice(0, -1), ...upper.slice(0, -1)];
  return `M${round.map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join("L")}Z`;
};

type Stroke = {
  // Where the pen is, how hard it is pressed and how far it has come.
  x: number[];
  y: number[];
  pressed: number[];
  run: number[];
  // swept[i] is what the nib covers between point i and the next.
  swept: string[];
  // When the pen is set down and when it is lifted, as shares of the line's
  // time.
  from: number;
  to: number;
};
type Planned = {
  glyph: Glyph;
  strokes: Stroke[];
  from: number;
  to: number;
};

// Every stroke of a line, in the order it is written, with its share of the
// line's time.
const plan = (line: Line): Planned[] => {
  let clock = 0;
  let last: Point | null = null;
  const planned: Planned[] = line.glyphs.map((glyph) => {
    const strokes = glyph.strokes.map((flat) => {
      const x: number[] = [];
      const y: number[] = [];
      const pressed: number[] = [];
      const run: number[] = [];
      for (let at = 0; at < flat.length; at += 3) {
        const place = at / 3;
        x.push(flat[at]);
        y.push(flat[at + 1]);
        pressed.push(flat[at + 2]);
        run.push(
          place === 0
            ? 0
            : run[place - 1] +
                Math.hypot(x[place] - x[place - 1], y[place] - y[place - 1]),
        );
      }
      const dabs = x.map((_, place) =>
        dab(x[place], y[place], pressed[place], glyph.nibAngle),
      );
      const swept = dabs
        .slice(0, -1)
        .map((first, place) => between(first, dabs[place + 1]));
      // The pen comes through the air from where it last left the page.
      const down: Point = [glyph.x + x[0], glyph.y + y[0]];
      if (last) {
        clock +=
          LIFT + IN_AIR * Math.hypot(down[0] - last[0], down[1] - last[1]);
      }
      const from = clock;
      clock += SET_DOWN + run[run.length - 1];
      last = [glyph.x + x[x.length - 1], glyph.y + y[y.length - 1]];
      return { x, y, pressed, run, swept, from, to: clock };
    });
    return { glyph, strokes, from: 0, to: 0 };
  });
  for (const letter of planned) {
    for (const stroke of letter.strokes) {
      stroke.from /= clock;
      stroke.to /= clock;
    }
    letter.from = letter.strokes[0].from;
    letter.to = letter.strokes[letter.strokes.length - 1].to;
  }
  return planned;
};

// What the nib has covered of a stroke by a moment of the line's time.
const covered = (stroke: Stroke, written: number, angle: number): string => {
  if (written <= stroke.from) {
    return "";
  }
  if (written >= stroke.to) {
    return stroke.swept.join("");
  }
  const share = (written - stroke.from) / (stroke.to - stroke.from);
  const paced = (1 - EASED) * share + EASED * share * share * (3 - 2 * share);
  const reached = paced * stroke.run[stroke.run.length - 1];
  let place = 0;
  while (place < stroke.run.length - 2 && stroke.run[place + 1] <= reached) {
    place++;
  }
  // From the last point the pen has passed to where it is now.
  const step = stroke.run[place + 1] - stroke.run[place];
  const part = step > 0 ? Math.min(1, (reached - stroke.run[place]) / step) : 1;
  const mix = (values: number[]) =>
    values[place] + part * (values[place + 1] - values[place]);
  return (
    stroke.swept.slice(0, place).join("") +
    between(
      dab(stroke.x[place], stroke.y[place], stroke.pressed[place], angle),
      dab(mix(stroke.x), mix(stroke.y), mix(stroke.pressed), angle),
    )
  );
};

// How much darker wet ink is: the share of `wet` laid over the ink's own
// colour on a stroke the pen is still writing.
const WET = 0.6;

// One line of the title. `written` is how much of the line's time has gone
// by: 0 before the pen is set down, 1 when it is lifted for the last time,
// and more after that, while the last strokes dry. `dries` is how long a
// stroke takes to dry, as a share of the line's time. `foot` is how far down
// the frame the line the letters stand on lies, and `size` the height of the
// type.
export const Handwritten: React.FC<{
  line: number;
  written: number;
  dries: number;
  foot: number;
  size: number;
  ink: string;
  wet: string;
}> = ({ line, written, dries, foot, size, ink, wet }) => {
  const planned = useMemo(() => plan(LINES[line]), [line]);
  const perUnit = size / title.unitsPerEm;
  const left = WIDTH / 2 - (LINES[line].advance * perUnit) / 2;
  return (
    <svg
      width={WIDTH}
      height={HEIGHT}
      style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}
    >
      <g transform={`translate(${left} ${foot}) scale(${perUnit} ${-perUnit})`}>
        {planned.map((letter, place) => {
          if (written <= letter.from) {
            return null;
          }
          const { glyph, strokes } = letter;
          const angle = glyph.nibAngle;
          const pen = `pen-${line}-${place}`;
          return (
            <g key={place} transform={`translate(${glyph.x} ${glyph.y})`}>
              {written >= letter.to ? (
                <path d={glyph.outline} fill={ink} />
              ) : (
                <>
                  <clipPath id={pen}>
                    <path
                      d={strokes
                        .map((stroke) => covered(stroke, written, angle))
                        .join("")}
                    />
                  </clipPath>
                  <path
                    d={glyph.outline}
                    fill={ink}
                    clipPath={`url(#${pen})`}
                  />
                </>
              )}
              {/* The strokes that are still wet, each darker by how wet. */}
              {strokes.map((stroke, order) => {
                const dry = (written - stroke.to) / dries;
                if (written <= stroke.from || dry >= 1) {
                  return null;
                }
                return (
                  <React.Fragment key={order}>
                    <clipPath id={`${pen}-${order}`}>
                      <path d={covered(stroke, written, angle)} />
                    </clipPath>
                    <path
                      d={glyph.outline}
                      fill={wet}
                      opacity={WET * (1 - Math.max(0, dry))}
                      clipPath={`url(#${pen}-${order})`}
                    />
                  </React.Fragment>
                );
              })}
            </g>
          );
        })}
      </g>
    </svg>
  );
};
