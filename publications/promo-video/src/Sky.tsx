import "@fontsource/im-fell-english/400.css";
import "@fontsource/im-fell-english/400-italic.css";
import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  continueRender,
  delayRender,
  Easing,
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
//            comes to rest on the chart.
//  95 - 215  The sky: as the camera comes to rest the face is laid on the
//            chart, the sun and the moon come out from behind it, and the
//            twelve medallions are laid one by one in a ring that turns.
// 226 - 326  The title: the middle clears and the title is written on. It
//            is written by frame 284 and holds to the end.
// `titleFrom` is the frame the title part starts on (226 in the cut above).
const FONT = "IM Fell English";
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
    Promise.all([
      document.fonts.load(`400 180px "${FONT}"`),
      document.fonts.load(`italic 400 78px "${FONT}"`),
    ]).then(() => continueRender(handle));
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
  frame: number;
  top: number;
  nearer: number;
  clear: number;
}> = ({ frame, top, nearer, clear }) => {
  // What the camera passes over is smeared along the way it travels.
  const smear = SHUTTER * (below(frame - 0.5) - below(frame + 0.5));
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

// A paper disc laid on the page: `down` runs from 0 (held above the page) to
// 1 (lying on it). `gone` lifts it off again.
const Piece: React.FC<{
  file: string;
  x: number;
  y: number;
  across: number;
  down: number;
  gone?: number;
}> = ({ file, x, y, across, down, gone = 0 }) => {
  if (down <= 0 || gone >= 1) {
    return null;
  }
  const settle = Easing.out(Easing.back(1.5))(down);
  const height = 1 - settle + gone; // how far above the page it is held
  return (
    <Img
      src={staticFile(file)}
      style={{
        position: "absolute",
        left: x - across / 2,
        top: y - across / 2,
        width: across,
        height: across,
        opacity: Math.min(1, down * 3) * (1 - gone),
        transform: `scale(${1 + 0.55 * height}) rotate(${-16 * (1 - settle)}deg)`,
        filter: `drop-shadow(${7 + 26 * height}px ${9 + 34 * height}px ${9 + 20 * height}px rgba(${SHADOW}, ${0.42 - 0.12 * Math.min(1, height)}))`,
      }}
    />
  );
};

// The face is laid on a note of the music, as the camera comes to rest.
const LAID_FROM = 95;
const RING = { across: 735, down: 418, disc: 196 };
const FIRST_MEDALLION = LAID_FROM + 18;
const BETWEEN_MEDALLIONS = 8;

const Ring: React.FC<{ frame: number }> = ({ frame }) => {
  const turn = 0.11 * Math.max(0, frame - LAID_FROM);
  return (
    <>
      {sky.zodiac.map((file, place) => {
        const angle = ((-90 + 30 * place + turn) * Math.PI) / 180;
        const start = FIRST_MEDALLION + BETWEEN_MEDALLIONS * place;
        return (
          <Piece
            key={file}
            file={file}
            x={WIDTH / 2 + RING.across * Math.cos(angle)}
            y={HEIGHT / 2 + RING.down * Math.sin(angle)}
            across={RING.disc}
            down={interpolate(frame, [start, start + 14], [0, 1], CLAMP)}
          />
        );
      })}
    </>
  );
};

const Centre: React.FC<{ frame: number; titleFrom: number }> = ({
  frame,
  titleFrom,
}) => {
  const gone = interpolate(frame, [titleFrom, titleFrom + 18], [0, 1], CLAMP);
  // The sun and the moon come out from behind the face.
  const out = interpolate(frame, [LAID_FROM + 18, LAID_FROM + 40], [0, 1], {
    ...CLAMP,
    easing: Easing.out(Easing.back(1.3)),
  });
  const beside = interpolate(
    frame,
    [LAID_FROM + 18, LAID_FROM + 24],
    [0, 1],
    CLAMP,
  );
  return (
    <>
      <Piece
        file={sky.sun}
        x={WIDTH / 2 - 385 * out}
        y={HEIGHT / 2}
        across={200}
        down={beside}
        gone={gone}
      />
      <Piece
        file={sky.moon}
        x={WIDTH / 2 + 385 * out}
        y={HEIGHT / 2}
        across={200}
        down={beside}
        gone={gone}
      />
      <Piece
        file={sky.face}
        x={WIDTH / 2}
        y={HEIGHT / 2}
        across={310}
        down={interpolate(frame, [LAID_FROM, LAID_FROM + 16], [0, 1], CLAMP)}
        gone={gone}
      />
    </>
  );
};

// ---------------------------------------------------------------------------
// The title
// ---------------------------------------------------------------------------

// A line of lettering written on from left to right; `written` runs 0 to 1.
const Written: React.FC<{
  written: number;
  top: number;
  style: React.CSSProperties;
  children: string;
}> = ({ written, top, style, children }) => {
  const pen = interpolate(written, [0, 1], [-2, 112]);
  const mask = `linear-gradient(to right, black ${pen - 10}%, transparent ${pen}%)`;
  return (
    <div
      style={{
        position: "absolute",
        top,
        left: 0,
        width: "100%",
        display: "flex",
        justifyContent: "center",
      }}
    >
      <span
        style={{
          fontFamily: `"${FONT}", serif`,
          color: INK,
          whiteSpace: "nowrap",
          lineHeight: 1,
          padding: "0.12em 0.2em",
          textShadow: "0 0 18px rgba(250, 240, 215, 0.9)",
          maskImage: mask,
          WebkitMaskImage: mask,
          ...style,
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
      top={366}
      style={{ fontSize: 180 }}
    >
      Shekhinah
    </Written>
    <Written
      written={interpolate(frame, [38, 58], [0, 1], CLAMP)}
      top={592}
      style={{ fontSize: 78, fontStyle: "italic" }}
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
  const clear = interpolate(
    frame,
    [titleFrom + 4, titleFrom + 24],
    [0, 1],
    CLAMP,
  );
  return (
    <AbsoluteFill>
      <Sheet frame={frame} top={top} nearer={nearer} clear={clear} />
      {/* The pieces lie on the chart, so until the camera has come to rest
          they travel down the frame with it. */}
      <AbsoluteFill style={{ transform: `translateY(${-nearer * top}px)` }}>
        <Centre frame={frame} titleFrom={titleFrom} />
        <Ring frame={frame} />
      </AbsoluteFill>
      {frame >= titleFrom ? <Title frame={frame - titleFrom} /> : null}
      <Vignette />
    </AbsoluteFill>
  );
};
