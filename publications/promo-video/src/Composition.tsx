import { AbsoluteFill, Composition, Sequence } from "remotion";
import { Baths } from "./Baths";
import { Garden } from "./Garden";
import { Sky } from "./Sky";
import { DURATION, FPS, HEIGHT, SCENES, WIDTH } from "./timing";

// The frame, the length and the scene boundaries are set in timing.ts.
export const MyComposition = () => {
  return (
    <Composition
      id="Promo"
      component={Promo}
      durationInFrames={DURATION}
      fps={FPS}
      width={WIDTH}
      height={HEIGHT}
    />
  );
};

const Promo: React.FC = () => {
  const [garden, baths, sky, title] = SCENES;
  return (
    <AbsoluteFill style={{ backgroundColor: "#d9c9a3" }}>
      <Sequence
        from={garden.from}
        durationInFrames={garden.to - garden.from}
        name={garden.title}
      >
        <Garden />
      </Sequence>
      <Sequence
        from={baths.from}
        durationInFrames={baths.to - baths.from}
        name={baths.title}
      >
        <Baths />
      </Sequence>
      {/* The title is written over the sky, so the two run as one. */}
      <Sequence
        from={sky.from}
        durationInFrames={title.to - sky.from}
        name={`${sky.title} and the title`}
      >
        <Sky titleFrom={title.from - sky.from} />
      </Sequence>
    </AbsoluteFill>
  );
};
