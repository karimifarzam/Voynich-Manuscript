// The cut, in frames at 30 fps. One place to change the length of a scene.
// The scenes change on notes of the music: chimes ring at 9.19 and 22.32
// seconds into the track, which are frames 276 and 670. The shots of the
// baths change on chimes too (Baths.tsx).
export const FPS = 30;
export const WIDTH = 1920;
export const HEIGHT = 1080;

export const SCENES = [
  { id: "garden", title: "The garden", from: 0, to: 276 },
  { id: "baths", title: "The baths", from: 276, to: 670 },
  { id: "sky", title: "The sky", from: 670, to: 800 },
  {
    id: "title",
    title: "Shekhinah: The Divine Feminine",
    from: 800,
    to: 900,
  },
] as const;

export const DURATION = SCENES[SCENES.length - 1].to;
