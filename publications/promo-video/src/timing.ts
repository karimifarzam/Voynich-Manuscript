// The cut, in frames at 30 fps. One place to change the length of a scene.
// The scenes change on notes of the music: chimes ring at 6.85 and 19.13
// seconds into the track, which are frames 205 and 574. The shots of the
// baths change on chimes too, and the face is laid on the sky on one
// (Baths.tsx, Sky.tsx).
export const FPS = 30;
export const WIDTH = 1920;
export const HEIGHT = 1080;

export const SCENES = [
  { id: "garden", title: "The garden", from: 0, to: 205 },
  { id: "baths", title: "The baths", from: 205, to: 574 },
  { id: "sky", title: "The sky", from: 574, to: 800 },
  {
    id: "title",
    title: "Shekhinah: The Divine Feminine",
    from: 800,
    to: 900,
  },
] as const;

export const DURATION = SCENES[SCENES.length - 1].to;
