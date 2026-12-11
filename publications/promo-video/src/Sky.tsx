import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  continueRender,
  delayRender,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { Vignette } from "./Garden";
import { Shutter, SHUTTER } from "./Shutter";
import sky from "./sky.manifest.json";
import { HEIGHT, WIDTH } from "./timing";

// The sky and the title, as one run. Frames count from the start of the sky.
//   0 - 130  The rise: the camera travels up from the top of the pipes page
//            (f78r) into the star chart (f68r). The two lie on one sheet of
//            vellum, the chart above the page, so nothing moves but the
//            camera. It travels at one pace for two seconds, then slows and
//            comes to rest on the chart. The sky is already there: the
//            face, the sun and the moon lie on the chart, and round them
//            the twelve medallions are turning in their ring. They come
//            down into the frame with the chart.
// 130 - 230  The title: the middle clears and the title is written on. It
//            is written by frame 188 and holds to the end, the ring still
//            turning round it.
// `titleFrom` is the frame the title part starts on (130 in the cut above).
//
// The title is lettered in Voynich English, the film's own font: English
// letters drawn in the manuscript's hand (font/README.md).
const FONT = "Voynich English";
const FONT_FILE = "fonts/VoynichEnglish-Regular.woff2";
// How far the font's line reaches above and below the line the letters
// stand on, as a share of the font size. Its tall loops and its tails lie
// inside that.
const ABOVE = 1.06;
const BELOW = 0.38;
const INK = "rgb(58, 40, 24)";
const SHADOW = "70, 48, 20";

const CLAMP = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;

// The film waits for the lettering to load before any frame is drawn.
const useLettering = () => {
  const [handle] = useState(() => delayRender(`Loading ${FONT}`));
  useEffect(() => {
    const face = new FontFace(FONT, `url("${staticFile(FONT_FILE)}")`);
    face.load().then((loaded) => {
      document.fonts.add(loaded);
      continueRender(handle);
    });
  }, [handle]);
};

// ---------------------------------------------------------------------------
// The rise
// ---------------------------------------------------------------------------

// The backdrop is one tall sheet, as wide as the frame. The chart fills the
// frame at its top. The vellum runs on below it, and there the ink of the
// pipes page is laid on, with the top of that page at PAGE_TOP.
const PAGE_TOP = 1150;
const TRAVEL = PAGE_TOP - 20; // the camera starts just above the page
const CRUISE = 60; // frames at one pace
const SLOWS = 70; // frames in which it then comes to rest
// From the first frame to the last the camera also comes a very little nearer.
const NEARER = 0.00015;

// How far below the top of the sheet the top of the frame is. The camera's
// pace falls away along half a cosine, so there is no jolt where it begins
// to slow or where it stops.
const below = (frame: number) => {
  const slowed = Math.min(1, Math.max(0, (frame - CRUISE) / SLOWS));
  const covered =
    Math.min(frame, CRUISE) +
    SLOWS * (slowed / 2 + Math.sin(Math.PI * slowed) / (2 * Math.PI));
  return Math.max(0, TRAVEL * (1 - covered / (CRUISE + SLOWS / 2)));
};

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
      {smeared ? <Shutter across={0} down={smear} /> : null}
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
          filter: smeared ? "url(#shutter)" : undefined,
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

// A line of lettering written on from left to right; `written` runs 0 to 1.
// `foot` is how far down the frame the line the letters stand on lies.
const Written: React.FC<{
  written: number;
  foot: number;
  size: number;
  children: string;
}> = ({ written, foot, size, children }) => {
  const pen = interpolate(written, [0, 1], [-2, 112]);
  const mask = `linear-gradient(to right, black ${pen - 10}%, transparent ${pen}%)`;
  return (
    <div
      style={{
        position: "absolute",
        top: foot - ABOVE * size,
        left: 0,
        width: "100%",
        display: "flex",
        justifyContent: "center",
      }}
    >
      <span
        style={{
          fontFamily: `"${FONT}", serif`,
          fontSize: size,
          color: INK,
          whiteSpace: "nowrap",
          lineHeight: ABOVE + BELOW,
          padding: "0 0.2em",
          textShadow: "0 0 18px rgba(250, 240, 215, 0.9)",
          maskImage: mask,
          WebkitMaskImage: mask,
        }}
      >
        {children}
      </span>
    </div>
  );
};

const Title: React.FC<{ frame: number }> = ({ frame }) => (
  <>
    <Written
      written={interpolate(frame, [16, 44], [0, 1], CLAMP)}
      foot={566}
      size={212}
    >
      Shekhinah
    </Written>
    <Written
      written={interpolate(frame, [38, 58], [0, 1], CLAMP)}
      foot={716}
      size={92}
    >
      The Divine Feminine
    </Written>
  </>
);

// ---------------------------------------------------------------------------

export const Sky: React.FC<{ titleFrom: number }> = ({ titleFrom }) => {
  useLettering();
  const frame = useCurrentFrame();
  const top = below(frame);
  const nearer = 1 + NEARER * frame;
  // What the camera passes over is smeared along the way it travels.
  const smear = SHUTTER * (below(frame - 0.5) - below(frame + 0.5));
  const gone = interpolate(frame, [titleFrom, titleFrom + 18], [0, 1], CLAMP);
  const clear = interpolate(
    frame,
    [titleFrom + 4, titleFrom + 24],
    [0, 1],
    CLAMP,
  );
  return (
    <AbsoluteFill>
      <Sheet top={top} nearer={nearer} clear={clear} smear={smear} />
      {/* The pieces lie on the chart, so until the camera has come to rest
          they travel down the frame with it, smeared as it is. */}
      <AbsoluteFill
        style={{
          transform: `translateY(${-nearer * top}px)`,
          filter: smear > 0.2 ? "url(#shutter)" : undefined,
        }}
      >
        <Centre gone={gone} />
        <Ring frame={frame} />
      </AbsoluteFill>
      {frame >= titleFrom ? <Title frame={frame - titleFrom} /> : null}
      <Vignette />
    </AbsoluteFill>
  );
};
