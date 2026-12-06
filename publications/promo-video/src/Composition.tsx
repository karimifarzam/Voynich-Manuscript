import { AbsoluteFill, Composition, Sequence } from "remotion";
import { Garden } from "./Garden";
import { DURATION, FPS, HEIGHT, SCENES, WIDTH } from "./timing";

// The frame, the length and the scene boundaries are set in timing.ts.
// A scene that is not built yet shows as a labelled vellum card.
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
  return (
    <AbsoluteFill style={{ backgroundColor: "#d9c9a3" }}>
      {SCENES.map((scene) => (
        <Sequence
          key={scene.id}
          from={scene.from}
          durationInFrames={scene.to - scene.from}
          name={scene.title}
        >
          {scene.id === "garden" ? (
            <Garden />
          ) : (
            <AbsoluteFill
              style={{
                alignItems: "center",
                justifyContent: "center",
                fontFamily: "Georgia, serif",
                fontSize: 72,
                color: "#4a3520",
              }}
            >
              {scene.title}
            </AbsoluteFill>
          )}
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
