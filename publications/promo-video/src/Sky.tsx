import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { Vignette } from "./Garden";
import { Handwritten } from "./Handwriting";
import { Shutter, SHUTTER } from "./Shutter";
import sky from "./sky.manifest.json";
import { HEIGHT, WIDTH } from "./timing";

// The sky and the title, as one run. Frames count from the start of the sky.
//   0 - 240  The rise: the camera travels up from the top of the pipes page
//            (f78r) into the star chart (f68r). The two lie on one sheet of
//            vellum, the chart above the page, so nothing moves but the
//            camera. It sets out slowly, while the page is still coming up
//            through the rose (Composition.tsx), gathers pace, travels at
//            one pace for two seconds, and then takes nearly four to come
//            to rest on the chart. The sky is already there: the face, the
//            sun and the moon lie on the chart, and round them the twelve
//            medallions are turning in their ring. They come down into the
//            frame with the chart.
// 220 - 364  The title. As the camera comes to rest, the face, the sun and
//            the moon lift away and the stars in the middle fade. The title
//            is then written on the page by hand, stroke by stroke: the
//            name from frame 236, the line under it from 292. It is whole
//            by frame 338 and holds to the end, the ring still turning
//            round it.
// `titleFrom` is the frame the camera comes to rest on (240 in the cut
// above), and `length` the whole run.
//
// The title is lettered in Voynich English, the film's own font: English
// letters drawn in the manuscript's hand (font/README.md). Handwriting.tsx
// writes it along the way the font's pen went.
const INK = "rgb(58, 40, 24)";
// The same ink while it is wet.
const WET_INK = "rgb(22, 13, 6)";
const SHADOW = "70, 48, 20";

const CLAMP = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;

// ---------------------------------------------------------------------------
// The rise
// ---------------------------------------------------------------------------

// The backdrop is one tall sheet, as wide as the frame. The chart fills the
// frame at its top. The vellum runs on below it, and there the ink of the
// pipes page is laid on, with the top of that page at PAGE_TOP.
const PAGE_TOP = 1150;
const TRAVEL = PAGE_TOP - 20; // the camera starts just above the page
const CRUISE = 60; // frames at one pace
// The rise fills the frames before the title. What is left of them round the
// frames at one pace is shared out: seven parts in which the camera gathers
// pace to eleven in which it comes to rest.
const GATHERS = 7 / 18;
// Its pace on the first frame, as a share of its full pace.
const SETS_OUT = 0.12;
// From the first frame to the last the camera also comes a very little nearer.
const NEARER = 0.0001;

// How far the camera has come by a frame of a rise of `length` frames,
// counted in frames at full pace. Its pace changes along half a cosine each
// time, so there is no jolt where it begins to gather pace, where it begins
// to slow or where it stops.
const covered = (frame: number, length: number) => {
  const gathers = (length - CRUISE) * GATHERS;
  const slows = length - CRUISE - gathers;
  const gathering = Math.min(frame, gathers);
  const cruising = Math.min(Math.max(frame - gathers, 0), CRUISE);
  const slowing = Math.min(Math.max(frame - gathers - CRUISE, 0), slows);
  return (
    SETS_OUT * gathering +
    (1 - SETS_OUT) *
      (gathering / 2 -
        (gathers / (2 * Math.PI)) * Math.sin((Math.PI * gathering) / gathers)) +
    cruising +
    slowing / 2 +
    (slows / (2 * Math.PI)) * Math.sin((Math.PI * slowing) / slows)
  );
};

// How far below the top of the sheet the top of the frame is.
const below = (frame: number, length: number) =>
  Math.max(0, TRAVEL * (1 - covered(frame, length) / covered(length, length)));

const Sheet: React.FC<{
  top: number;
  nearer: number;
  clear: number;
  smear: number;
}> = ({ top, nearer, clear, smear }) => {
  const smeared = smear > 0.2;
  const middle =
    "radial-gradient(ellipse 760px 330px at 50% 50%, black 50%, transparent 100%)";
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {smeared ? <Shutter name="shutter-sky" across={0} down={smear} /> : null}
      {/* The camera sees the sheet from `top` down, and comes nearer about
          the middle of what it sees. */}
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width: WIDTH,
          transformOrigin: `${WIDTH / 2}px ${top + HEIGHT / 2}px`,
          transform: `translateY(${-top}px) scale(${nearer})`,
          filter: smeared ? "url(#shutter-sky)" : undefined,
        }}
      >
        <Img
          src={staticFile(sky.chart)}
          style={{ display: "block", width: WIDTH }}
        />
        {top + HEIGHT > PAGE_TOP ? (
          <Img
            src={staticFile(sky.pipes)}
            style={{
              position: "absolute",
              left: 0,
              top: PAGE_TOP,
              width: WIDTH,
              mixBlendMode: "multiply",
            }}
          />
        ) : null}
        {clear > 0 ? (
          <Img
            src={staticFile(sky.bare)}
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              width: WIDTH,
              height: HEIGHT,
              opacity: clear,
              maskImage: middle,
              WebkitMaskImage: middle,
            }}
          />
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------------
// The round pieces
// ---------------------------------------------------------------------------

// A paper disc lying on the page. `gone` lifts it off: 0 is lying, 1 is gone.
const Piece: React.FC<{
  file: string;
  x: number;
  y: number;
  across: number;
  gone?: number;
}> = ({ file, x, y, across, gone = 0 }) => {
  if (gone >= 1) {
    return null;
  }
  return (
    <Img
      src={staticFile(file)}
      style={{
        position: "absolute",
        left: x - across / 2,
        top: y - across / 2,
        width: across,
        height: across,
        opacity: 1 - gone,
        transform: `scale(${1 + 0.55 * gone})`,
        filter: `drop-shadow(${7 + 26 * gone}px ${9 + 34 * gone}px ${9 + 20 * gone}px rgba(${SHADOW}, ${0.42 - 0.12 * gone}))`,
      }}
    />
  );
};

// The twelve medallions lie in a ring that turns from the first frame, by
// this many degrees a frame.
const RING = { across: 735, down: 418, disc: 196, turns: 0.11 };

const Ring: React.FC<{ frame: number }> = ({ frame }) => (
  <>
    {sky.zodiac.map((file, place) => {
      const angle = ((-90 + 30 * place + RING.turns * frame) * Math.PI) / 180;
      return (
        <Piece
          key={file}
          file={file}
          x={WIDTH / 2 + RING.across * Math.cos(angle)}
          y={HEIGHT / 2 + RING.down * Math.sin(angle)}
          across={RING.disc}
        />
      );
    })}
  </>
);

// The face with the sun and the moon on either side of it. They are lifted
// off when the title comes.
const Centre: React.FC<{ gone: number }> = ({ gone }) => (
  <>
    <Piece
      file={sky.sun}
      x={WIDTH / 2 - 385}
      y={HEIGHT / 2}
      across={200}
      gone={gone}
    />
    <Piece
      file={sky.moon}
      x={WIDTH / 2 + 385}
      y={HEIGHT / 2}
      across={200}
      gone={gone}
    />
    <Piece
      file={sky.face}
      x={WIDTH / 2}
      y={HEIGHT / 2}
      across={310}
      gone={gone}
    />
  </>
);

// ---------------------------------------------------------------------------
// The title
// ---------------------------------------------------------------------------

// The middle begins to clear this many frames before the camera comes to
// rest. By then the camera has four pixels left to go.
const EARLY = 20;
// When each line is written, in frames from there. The name takes a second
// and three quarters. The pen is then carried down to the line under it,
// which is written in a smaller, quicker hand and is whole 0.87 seconds
// before the film ends.
const WRITES = { name: [16, 68], under: [72, 118] };
// A stroke is wet for this many frames after the pen leaves it.
const DRIES = 10;

// The title lies on the page. `place` is how the page is seen on this frame
// against how it is seen on the last: the camera is still coming a very
// little nearer, and the writing stays where it was put.
const Title: React.FC<{ frame: number; place: string }> = ({
  frame,
  place,
}) => {
  const line = (from: number, to: number) => ({
    written: interpolate(frame, [from, to], [0, 1], {
      extrapolateLeft: "clamp",
    }),
    dries: DRIES / (to - from),
    ink: INK,
    wet: WET_INK,
  });
  return (
    <AbsoluteFill
      style={{
        transform: place,
        // The vellum is a little paler close round the ink.
        filter: "drop-shadow(0 0 9px rgba(250, 240, 215, 0.9))",
      }}
    >
      <Handwritten
        line={0}
        foot={548}
        size={212}
        {...line(WRITES.name[0], WRITES.name[1])}
      />
      <Handwritten
        line={1}
        foot={722}
        size={92}
        {...line(WRITES.under[0], WRITES.under[1])}
      />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------------

export const Sky: React.FC<{ titleFrom: number; length: number }> = ({
  titleFrom,
  length,
}) => {
  const frame = useCurrentFrame();
  // The camera comes to rest as the title begins.
  const top = below(frame, titleFrom);
  const nearer = 1 + NEARER * frame;
  // What the camera passes over is smeared along the way it travels.
  const smear =
    SHUTTER * (below(frame - 0.5, titleFrom) - below(frame + 0.5, titleFrom));
  const clears = titleFrom - EARLY;
  const gone = interpolate(frame, [clears, clears + 18], [0, 1], CLAMP);
  const clear = interpolate(frame, [clears + 4, clears + 24], [0, 1], CLAMP);
  return (
    <AbsoluteFill>
      <Sheet top={top} nearer={nearer} clear={clear} smear={smear} />
      {/* The pieces lie on the chart, so until the camera has come to rest
          they travel down the frame with it, smeared as it is. */}
      <AbsoluteFill
        style={{
          transform: `translateY(${-nearer * top}px)`,
          filter: smear > 0.2 ? "url(#shutter-sky)" : undefined,
        }}
      >
        <Centre gone={gone} />
        <Ring frame={frame} />
      </AbsoluteFill>
      {frame >= clears ? (
        <Title
          frame={frame - clears}
          place={`translateY(${-nearer * top}px) scale(${nearer / (1 + NEARER * (length - 1))})`}
        />
      ) : null}
      <Vignette />
    </AbsoluteFill>
  );
};
