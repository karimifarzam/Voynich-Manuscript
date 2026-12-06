// The cut, in frames at 30 fps. One place to change the length of a scene.
export const FPS = 30;
export const WIDTH = 1920;
export const HEIGHT = 1080;

const seconds = (value: number) => Math.round(value * FPS);

export const SCENES = [
  { id: "garden", title: "The garden", from: seconds(0), to: seconds(8) },
  { id: "baths", title: "The baths", from: seconds(8), to: seconds(19.5) },
  { id: "sky", title: "The sky", from: seconds(19.5), to: seconds(26.5) },
  {
    id: "title",
    title: "Shekhinah: The Divine Feminine",
    from: seconds(26.5),
    to: seconds(30),
  },
] as const;

export const DURATION = SCENES[SCENES.length - 1].to;
