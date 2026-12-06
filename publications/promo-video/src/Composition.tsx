import { AbsoluteFill, Composition, Sequence } from "remotion";
import { DURATION, FPS, HEIGHT, SCENES, WIDTH } from "./timing";

// Scaffold: the frame, the length and the scene boundaries are final;
// each scene is a labelled vellum card until its layers are built.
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
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
