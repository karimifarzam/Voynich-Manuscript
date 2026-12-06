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
import sky from "./sky.manifest.json";
import { HEIGHT, WIDTH } from "./timing";

// The sky and the title, as one run. Frames count from the start of the sky.
//   0 -  60  Up the pipes: the camera rises along the pipes of f78r and the
//            star chart is drawn down over the page like a fresh sheet.
//  60 - 210  The sky: the face, the sun and the moon are laid on the chart,
//            then the twelve medallions one by one, in a ring that turns.
// 210 - 315  The title: the middle clears and the title is written on. The
//            last second and a half holds.
// `titleFrom` is the frame the title part starts on (210 in the cut above).
const CHART_ARRIVES = 60;
const FONT = "IM Fell English";
const INK = "rgb(58, 40, 24)";
const SHADOW = "70, 48, 20";

const CLAMP = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;

// Cut-outs hold each pose for two frames; the camera moves on every frame.
const onTwos = (frame: number) => Math.floor(frame / 2) * 2;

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
// Up the pipes
// ---------------------------------------------------------------------------

const Pipes: React.FC<{ frame: number }> = ({ frame }) => {
  const { file, box } = sky.pipes;
  const perPixel = WIDTH / (box[2] - box[0]);
  // The top of the frame climbs from the mouth of the pool to the top of the page.
  const top = interpolate(frame, [0, 46], [700, box[1]], {
    ...CLAMP,
    easing: Easing.bezier(0.3, 0, 0.3, 1),
  });
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Img
        src={staticFile(file)}
        style={{
          position: "absolute",
          left: 0,
          top: (box[1] - top) * perPixel,
          width: WIDTH,
          maxWidth: "none",
        }}
      />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------------
// The chart
// ---------------------------------------------------------------------------

const Chart: React.FC<{ frame: number; clear: number }> = ({
  frame,
  clear,
}) => {
  // Drawn down from above the frame, then a slow push in for the rest of the film.
  const drawn = interpolate(frame, [22, CHART_ARRIVES - 2], [0, 1], {
    ...CLAMP,
    easing: Easing.out(Easing.cubic),
  });
  const push = interpolate(frame, [CHART_ARRIVES, 315], [1, 1.05], CLAMP);
  const middle =
    "radial-gradient(ellipse 760px 330px at 50% 50%, black 50%, transparent 100%)";
  return (
    <AbsoluteFill
      style={{
        transform: `translateY(${(drawn - 1) * (HEIGHT + 80)}px)`,
        boxShadow: `0 22px 50px rgba(${SHADOW}, 0.55)`,
      }}
    >
      <AbsoluteFill style={{ overflow: "hidden" }}>
        <AbsoluteFill style={{ transform: `scale(${push})` }}>
          <Img
            src={staticFile(sky.chart)}
            style={{ width: "100%", height: "100%" }}
          />
          {clear > 0 ? (
            <Img
              src={staticFile(sky.bare)}
              style={{
                position: "absolute",
                width: "100%",
                height: "100%",
                opacity: clear,
                maskImage: middle,
                WebkitMaskImage: middle,
              }}
            />
          ) : null}
        </AbsoluteFill>
      </AbsoluteFill>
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

const RING = { across: 735, down: 418, disc: 196 };
const FIRST_MEDALLION = 78;
const BETWEEN_MEDALLIONS = 9;

const Ring: React.FC<{ frame: number }> = ({ frame }) => {
  const turn = 0.11 * Math.max(0, onTwos(frame) - CHART_ARRIVES);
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
            down={interpolate(
              onTwos(frame),
              [start, start + 14],
              [0, 1],
              CLAMP,
            )}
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
  const posed = onTwos(frame);
  const gone = interpolate(posed, [titleFrom, titleFrom + 18], [0, 1], CLAMP);
  // The sun and the moon come out from behind the face.
  const out = interpolate(posed, [72, 94], [0, 1], {
    ...CLAMP,
    easing: Easing.out(Easing.back(1.3)),
  });
  const beside = interpolate(posed, [72, 78], [0, 1], CLAMP);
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
        down={interpolate(posed, [54, 70], [0, 1], CLAMP)}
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
  const clear = interpolate(
    frame,
    [titleFrom + 4, titleFrom + 24],
    [0, 1],
    CLAMP,
  );
  return (
    <AbsoluteFill>
      {frame < CHART_ARRIVES ? <Pipes frame={frame} /> : null}
      <Chart frame={frame} clear={clear} />
      <Centre frame={frame} titleFrom={titleFrom} />
      <Ring frame={frame} />
      {frame >= titleFrom ? <Title frame={frame - titleFrom} /> : null}
      <Vignette />
    </AbsoluteFill>
  );
};
