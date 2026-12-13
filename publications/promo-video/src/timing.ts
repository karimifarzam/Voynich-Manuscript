// The cut, in frames at 30 fps. One place to change the length of a scene.
// The scenes change on notes of the music: chimes ring at 9.19, 22.30 and
// 24.80 seconds into the track, which are frames 276, 669 and 744. The
// shots of the baths change on chimes too (Baths.tsx).
//
// The sky begins before the baths end. Over the frames the two share, the
// last bath shot, the rose, dissolves into the sky, and the sky is whole on
// the second chime. The title's scene begins on the frame the camera comes
// to rest, which is the third. Sky.tsx begins to clear the middle of the
// chart for the title a little before that.
export const FPS = 30;
export const WIDTH = 1920;
export const HEIGHT = 1080;

export const SCENES = [
  { id: "garden", title: "The garden", from: 0, to: 276 },
  { id: "baths", title: "The baths", from: 276, to: 670 },
  { id: "sky", title: "The sky", from: 626, to: 744 },
  {
    id: "title",
    title: "Shekhinah: The Divine Feminine",
    from: 744,
    to: 990,
  },
] as const;

export const DURATION = SCENES[SCENES.length - 1].to;
