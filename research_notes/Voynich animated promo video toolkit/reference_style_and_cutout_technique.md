# Reference style ("The Tale of the Three Brothers") and cutout / 2.5D technique for an animated-manuscript promo

Research date: 6 December 2026. Prices and versions are as found on that date; older figures are marked. Vendor pages are preferred; where a figure comes from a third-party comparison page this is said.

## 1. Who made the Three Brothers sequence, what inspired it, how was it built, how long did it take, and what did the makers say about design?

### Takeaway
It is a 2 min 40 s fully 3D CG piece (Maya, ZBrush, mental ray, Houdini, nCloth, Nuke) directed by Ben Hibon and made by a Framestore commercials team of up to 32 people over about six months, designed to look like backlit paper silhouettes and Asian shadow puppets. The look comes less from the puppets than from four decisions: tell everything in silhouette and pose, keep a real lens moving all the time, hang paper texture in depth rather than over the lens, and never cut.

### Cited Findings

Credits, scale and schedule
- The sequence runs 2'40", was directed by Ben Hibon, led for Framestore by Dale Newton, and "required over six months of work by a team that peaked at 32 Framestore VFX artists". It went to Framestore's commercials team on the strength of their storybook sequence for The Tale of Despereaux. — [Framestore case study](https://www.framestore.com/work/tale-three-brothers-harry-potter)
- Named crew: compositors Russell Dodgson and Adam Rowland (Nuke), CG supervisor James Healy (rigging and nCloth pipeline), Martin Aufinger (Houdini, the bridge). — [AWN news, 29 Nov 2010](https://www.awn.com/news/framestore-commercials-creates-storybook-animation-deathly-hallows-pt-1)
- Lead animator was Mike Mellor. — [Digital Media World interview with Dale Newton](https://www.digitalmediaworld.tv/in-depth/harry-potter-and-the-deathly-hallows-the-tale-of-the-three-brothers)
- Intern Alexis Liddell worked on design for the whole show; "we were able to get pretty much all of the key concepts from a design point of view by about six weeks into pre-production". — [fxguide, Newton interview, 23 Nov 2010](https://www.fxguide.com/fxfeatured/framestore_deathly_hallows_animation/)
- Liddell, a former Gobelins student, designed the environments (bridge, tavern, room). The job went to the advertising department "since it had a production pipeline that was already more flexible". — [Annecy 2012 conference summary](https://www.annecyfestival.com/about/archives/2012/2012-conferences/2012-conferences-summaries:100000300848)
- Hibon was approached by producer David Heyman after his short Codehunters; he met David Yates and production designer Stuart Craig for an hour, then "went off and storyboarded it based on the few pages they gave me from the book ... There was no pitch, there was no competition." — [vfxblog, Hibon interview, 22 Feb 2017](https://vfxblog.com/2017/02/22/tale-of-three-brothers-director-ben-hibon-on-his-next-creative-adventures-at-luma-pictures/)

Stated inspirations
- Newton: "The producers came along with the suggestion of creating something in the vein of Lotte Reiniger ... What we got out of that was a certain simplicity and naivety. We knew it had to be told very graphically with bold silhouettes." — [fxguide, Newton](https://www.fxguide.com/fxfeatured/framestore_deathly_hallows_animation/)
- Hibon on merging two sources: Reiniger's "scissor cut out, silhouette style" plus "Asian shadow plays and puppetry -- very crudely articulated puppets on sticks. I thought that merging the two things would look wonderful." — [AWN, Hibon interview, 3 Dec 2010](https://www.awn.com/animationworld/shadow-play-potters-tale-three-brothers)
- Hibon: "we needed to go with a low-fi, very textured, very warm and very simple illustrated world. It was influenced by Eastern European stop-motion kind of animation, including animation by Lotte Reiniger"; "early etching designs were things we looked to". — [fxguide, Hibon interview, 7 Jan 2011](https://www.fxguide.com/fxfeatured/director-deathly-hallow-animation/)
- Newton names "traditional shadow puppetry from India and the far east". — [Digital Media World](https://www.digitalmediaworld.tv/in-depth/harry-potter-and-the-deathly-hallows-the-tale-of-the-three-brothers)
- Further references named at Annecy: illustrators Arthur Rackham and Edmund Dulac. — [Annecy 2012 summary](https://www.annecyfestival.com/about/archives/2012/2012-conferences/2012-conferences-summaries:100000300848)
- The shadow-theatre device they copied: "The closer you were to the fire the more blurry the shadows became, whereas the closer you brought your puppet to the cloth ... the crisper it appeared. So we tried to transfer that device and use that in our animation." — [fxguide, Newton](https://www.fxguide.com/fxfeatured/framestore_deathly_hallows_animation/)

Why 3D rather than flat 2D
- Framestore first considered the flat-rig approach from Despereaux ("We built flat rigs but played with perspective") and "ditched that early on, realising that we would be moving the cameras around an awful lot, and there was no way to maintain the 2D". — [fxguide, Newton](https://www.fxguide.com/fxfeatured/framestore_deathly_hallows_animation/)
- Hibon: "What 2D is able to do in terms of narration is fairly limited, in the sense that we lose the language of camera ... We tried to keep the camera moving all the time ... you're still getting depth of field and pans and racks. You're still looking through a lens." — [fxguide, Hibon](https://www.fxguide.com/fxfeatured/director-deathly-hallow-animation/)

Software and pipeline
- "The pipeline involved modelling in Maya. We had to put things through Zbrush if they needed any sort of displacement. Then things were rendered though mental ray. For the bridge part of the sequence where it grows, we used Houdini and rendered in RenderMan. We used nCloth for the robes and the bride's dress ... And then there was Nuke for compositing." — [fxguide, Newton](https://www.fxguide.com/fxfeatured/framestore_deathly_hallows_animation/)
- Render passes sent to Nuke included "RGB Light and shadow; depth; incidence". — [AWN news](https://www.awn.com/news/framestore-commercials-creates-storybook-animation-deathly-hallows-pt-1)
- Texturing: colour and displacement maps in ZBrush so that "even though the designs were quite stylised with very clean-looking curves, there were actually no clean curves and no straight lines". Detail was built everywhere because they did not yet know where light would fall. — [fxguide, Newton](https://www.fxguide.com/fxfeatured/framestore_deathly_hallows_animation/)

The "paper fog" (the single most distinctive trick)
- The problem: with a moving camera a flat paper overlay "would look like it was moving over the the paper texture too, like some dirt on the screen". The fix: "create layers of paper that he could insert between the renders, but in 3D in Nuke". — [fxguide, Newton](https://www.fxguide.com/fxfeatured/framestore_deathly_hallows_animation/)
- Newton in more detail: Adam Rowland "created a three dimensional paper fog in Nuke, like a textured screen through which the cameras could move freely in space ... we tried letting the camera travel through very fine layers of this texture as if they were hanging in the air, which meant placing the 'screens' of texture in and amidst the action and controlling their opacity". Paper textures were also projected onto set geometry "to degrade the environments slightly while keeping a uniform grain and tonal balance". — [Digital Media World](https://www.digitalmediaworld.tv/in-depth/harry-potter-and-the-deathly-hallows-the-tale-of-the-three-brothers)
- "Backgrounds were based on digital photographic textures of backlit paper, layered to create depth and translucency." — [Digital Media World](https://www.digitalmediaworld.tv/in-depth/harry-potter-and-the-deathly-hallows-the-tale-of-the-three-brothers)
- The Annecy write-up describes the source material for paper fog as "velum cloth dipped in coffee" and the result as "a strongly-textured picture book that comes to life (further enhanced by the vellum effect)". — [Annecy 2012 summary](https://www.annecyfestival.com/about/archives/2012/2012-conferences/2012-conferences-summaries:100000300848)
- Hibon lists what had to be rebuilt in 3D: "the feel of the shadow puppetry and the pulsing light, the quality and texture of the canvas ... so we devised some 3D grain with the camera flying through." — [AWN, Hibon](https://www.awn.com/animationworld/shadow-play-potters-tale-three-brothers)

Character design and animation style
- "we tried to purposely design puppets. So we didn't give the characters, for instance, whites in their eyes ... It all had to be told throughout their entire pose ... The hands do so much of the talking ... we should feel like we're watching a very clever puppet show, not a traditional character-animated movie." — [fxguide, Newton](https://www.fxguide.com/fxfeatured/framestore_deathly_hallows_animation/)
- Characters were animated "with slightly awkward jittery movements" to enhance the puppet feel. — [Digital Media World](https://www.digitalmediaworld.tv/in-depth/harry-potter-and-the-deathly-hallows-the-tale-of-the-three-brothers)
- Cloth was used to separate character types: the wizards' cloth has "a stiff puppet look", Death's has "an ethereal otherworldly movement". — [Framestore case study](https://www.framestore.com/work/tale-three-brothers-harry-potter)
- Death's veil was described as "like a piece of fine gauze floating through liquids", arrived at through "plenty of cloth passes" and finished in compositing. — [Annecy 2012 summary](https://www.annecyfestival.com/about/archives/2012/2012-conferences/2012-conferences-summaries:100000300848)

Frame rate
- "the team experimented with lowering the frames rate on elements in shots. Due to the moving cameras this was impossible as it generated excessive strobing. The only element that stayed on twos was the bridge." — [Framestore case study](https://www.framestore.com/work/tale-three-brothers-harry-potter)
- "Lead animator Mike Mellor even tried keeping the cameras on full frame rate while the characters stayed on twos, but in the end, the only element that stood up to it was the magical bridge forming sequence." — [Digital Media World](https://www.digitalmediaworld.tv/in-depth/harry-potter-and-the-deathly-hallows-the-tale-of-the-three-brothers)

Lighting, transitions and pacing
- Hibon: "we could have silhouettes and also have projected shadows on the canvas. And then we could play with a candle-lit quality to the lighting, almost a flickering kind of lighting that gives a beautiful vignette to everything." — [vfxblog](https://vfxblog.com/2017/02/22/tale-of-three-brothers-director-ben-hibon-on-his-next-creative-adventures-at-luma-pictures/)
- Hibon on cutting: "we had these seamless transitions that would surprise you but not in an abrupt or an upsetting way. The narration was already very well-paced and extremely rhythmic so it was very important to not disrupt that with cutting. I thought the cameras should be floating, and the transitions should be very, very smooth and very soft ... you would just discover things within other things like a wondrous little journey". — [vfxblog](https://vfxblog.com/2017/02/22/tale-of-three-brothers-director-ben-hibon-on-his-next-creative-adventures-at-luma-pictures/)
- "Ben also wanted to let the story unfold in what appeared to be a single flowing shot"; Newton refers to "a 90-second shot" when discussing cloth simulation. — [Digital Media World](https://www.digitalmediaworld.tv/in-depth/harry-potter-and-the-deathly-hallows-the-tale-of-the-three-brothers)
- The director "did not want a cut shot but a 2½ minute continuous take". — [Annecy 2012 summary](https://www.annecyfestival.com/about/archives/2012/2012-conferences/2012-conferences-summaries:100000300848)
- Audience position: "It was important to have an eerie feel of something that looks like it's unfolding: you're very much a voyeur of this tale." — [AWN, Hibon](https://www.awn.com/animationworld/shadow-play-potters-tale-three-brothers)

Design principles in the makers' words
- "Animation is smoke and mirrors at the end of the day. I'm always very led by the look I'm trying to achieve, but not necessarily the tools. It is always very important that you're looking at an end-frame and not how beautifully the hair is blowing in the wind. There's always that danger of being seduced by the amount of sheen you can put on everything." — [fxguide, Hibon](https://www.fxguide.com/fxfeatured/director-deathly-hallow-animation/)
- "It's very exciting because you're misusing the tools, but you might have some surprises along the way." — [AWN, Hibon](https://www.awn.com/animationworld/shadow-play-potters-tale-three-brothers)
- Newton's brief to himself: "how do you create a delicate, papery animated sequence in CGI?" — [Framestore case study](https://www.framestore.com/work/tale-three-brothers-harry-potter)

### Inferences
- Nothing in the sequence was hand-cut or photographed as puppets; the "handmade" quality is entirely texture, light and restraint added to clean CG. For a solo project starting from real 15th-century drawings the situation is reversed: the handmade surface already exists in the scans, and the work is adding depth, light and motion without destroying it.
- Framestore needed full 3D only because the camera orbits and travels in depth through sets. A 30-second piece whose camera only trucks, dollies and tilts through flat layers does not need 3D models; flat cut-out planes in 3D space (the Despereaux approach Framestore abandoned) are enough.
- "Paper fog" translates directly to a 2.5D setup: put several semi-transparent vellum-texture planes between the artwork planes at different depths, instead of one grain overlay on top. The Voynich pages are on vellum, so the texture source can be blank areas of the manuscript's own folios.

### Gaps
- I found no published shot or scene-transition count for the sequence, and no frame-accurate breakdown of how long each scene of the tale lasts. The sources only say it plays as one continuous shot of 2'40".
- No source states the film frame rate of the sequence explicitly (it is a theatrical feature, so 24 fps is assumed, not cited).
- Wikipedia pages for the film and for Ben Hibon were not opened; all facts above are from interviews and the studio's own page.
- The Cartoon Brew post (20 Nov 2010) was found but only credits Hibon as director and designer; it adds no technique detail. — [Cartoon Brew](https://www.cartoonbrew.com/feature-film/animated-sequence-in-harry-potter-and-the-deathly-hallows-31650.html)

## 2. What visual principles make it feel like a storybook, and which transfer to coloured ink-and-wash manuscript drawings?

### Takeaway
The storybook feel comes from a short list of rules that are independent of silhouettes: a warm limited palette on a visible paper ground, texture that lives in depth, a lens that never stops drifting, soft focus that falls off with distance from the "page", flickering vignetted light, puppet-like acting told through whole poses, and scene changes hidden inside the picture instead of cuts. All of these except pure black silhouette apply to coloured manuscript drawings; makers of manuscript-based animation add one more rule, which is to keep the motion a little stiff.

### Cited Findings
- Silhouette and pose: story "told very graphically with bold silhouettes"; no whites in the eyes; attitude "read through their entire pose"; hands do the talking. — [fxguide, Newton](https://www.fxguide.com/fxfeatured/framestore_deathly_hallows_animation/)
- Limited palette and paper: Hibon's initial artwork "laid the ground work for the sepia tones and the way that there was this paper grain across everything". — [fxguide, Newton](https://www.fxguide.com/fxfeatured/framestore_deathly_hallows_animation/)
- Texture in depth, not on the lens: paper screens placed "in and amidst the action" with controlled opacity. — [Digital Media World](https://www.digitalmediaworld.tv/in-depth/harry-potter-and-the-deathly-hallows-the-tale-of-the-three-brothers)
- Focus as a storytelling device: shadows blur with distance from the screen and sharpen close to it. — [fxguide, Newton](https://www.fxguide.com/fxfeatured/framestore_deathly_hallows_animation/)
- Continuous camera with real lens behaviour: "depth of field and pans and racks". — [fxguide, Hibon](https://www.fxguide.com/fxfeatured/director-deathly-hallow-animation/)
- Light: "candle-lit quality ... a flickering kind of lighting that gives a beautiful vignette to everything"; "the pulsing light". — [vfxblog](https://vfxblog.com/2017/02/22/tale-of-three-brothers-director-ben-hibon-on-his-next-creative-adventures-at-luma-pictures/); [AWN, Hibon](https://www.awn.com/animationworld/shadow-play-potters-tale-three-brothers)
- Transitions: "seamless ... very smooth and very soft"; "discover things within other things"; no cutting against the narration. — [vfxblog](https://vfxblog.com/2017/02/22/tale-of-three-brothers-director-ben-hibon-on-his-next-creative-adventures-at-luma-pictures/)
- Frame rate: animating on twos was wanted for a "gritty, hand made look" but strobed against the moving camera; only the bridge kept it. — [Framestore case study](https://www.framestore.com/work/tale-three-brothers-harry-potter)
- Stylised cloth and smoke: stiff cloth for mortals, flowing gauze for Death; Death "cloaked in veils and mist" developed with ambient-occlusion shadow tests. — [Framestore case study](https://www.framestore.com/work/tale-three-brothers-harry-potter); [Annecy 2012 summary](https://www.annecyfestival.com/about/archives/2012/2012-conferences/2012-conferences-summaries:100000300848)
- Lotte Reiniger's own backgrounds were not flat black: "cut from layers of transparent paper" and lit from below so that the background "appears as a more or less fantastic landscape". — [Reiniger, "Scissors Make Films", Sight and Sound 1936, republished by BFI](https://www.bfi.org.uk/sight-and-sound/features/scissors-make-films-lotte-reiniger-creating-her-magical-animations)
- Parallel rule set from The Secret of Kells: "the medieval world is really flat with false perspective and lots of color like medieval art ... for the dream sequences, we went even flatter and simpler. We tried to do something like Monty Python." — [AWN, Tomm Moore interview, 15 Dec 2009](https://www.awn.com/animationworld/moore-illuminates-secret-kells)
- Kells also used page devices as film grammar: borders added to the screen "to help show mood or create atmosphere and to change the shape of the space", and triptych compositions "to show time passing". — [ScreenAnarchy, Tomm Moore interview, 2009](https://screenanarchy.com/2009/10/an-interview-with-director-tomm-moore.html)
- Stiffness as a virtue when animating a historical artwork: Hocus Pocus Studio on the Bayeux Tapestry (2026): "wanted to bring it alive with movement but still make it feel like it was embroidered. So sometimes the animation is intentionally a little stiff in places". Their main challenge was "staying faithful to the original artwork". — [Hocus Pocus Studio](https://www.hocuspocus.studio/work/bayeux-tapestry-british-museum)
- Risk named by two teams: sliding into Monty Python pastiche. Pentiment's art director dropped baked-in painterly textures on characters because it "ended up feeling too puppetey" and would trigger "the association with, like, Monty Python characters". The BBC's 2026 Bayeux animators wanted to avoid "ending up in Monty Pythonesque territory, as pastiche". — [GamesHub, Hannah Kennedy interview, 2022](https://www.gameshub.com/news/features/pentiment-interview-xbox-obsidian-entertainment-hannah-kennedy-art-director-34642/); [BBC media pack, Sept 2026](https://www.bbc.com/mediacentre/mediapacks/secrets-of-the-bayeux-tapestry)
- Line-weight consistency: on Pentiment, line weight had to be matched "to the scene size always not to the texture size", and camera zoom range was limited so 2D texture density held up. — [Noclip, Hannah Kennedy extended interview (transcript)](https://www.youtube.com/watch?v=ziRz2KsRh_k)

### Inferences
What transfers to coloured ink-and-wash drawings, and how (all inference from the findings above):

| Three Brothers principle | Transfers? | Adaptation for manuscript art |
| --- | --- | --- |
| Black silhouettes | Partly | The drawings are brown ink line with green, blue, red and yellow wash, so they should stay in colour. Use silhouette only for out-of-focus foreground framing shapes (dark plant cut-outs passing close to camera) and for readable poses. |
| Sepia limited palette | Yes, already present | Keep the vellum as the ground everywhere; do not add colours the scribe did not use; grade lightly toward warm. |
| Paper grain in depth ("paper fog") | Yes | Thin vellum-texture planes between layers; never a single static grain overlay if the camera moves. |
| Blur with distance from the page | Yes | Shallow depth of field on the virtual camera; the layer "on the page" is sharp, layers lifted off it soften. |
| Projected shadows on the canvas | Yes | Soft contact shadows under each cut-out so it reads as paper lifted off vellum. |
| Candle flicker and vignette | Yes | A slow irregular exposure flicker and dark corners; keep amplitude low so the wash colours do not pump. |
| Always-moving camera | Yes | Slow truck, dolly or tilt in every second of the film. |
| Seamless transitions | Yes | Move from garden to pool to sky by passing through a foreground element or by tilting up, not by cutting. |
| Whole-pose puppet acting | Yes | The small bathing figures have tiny faces; act with arms, torsos, bobbing and sliding. |
| Stiff versus flowing motion | Yes | Figures slightly stiff and stepped; water, vapour and stars fluid, to separate "alive" from "elemental". |
| Animating on twos | With care | Only for elements, never for the camera (see section 6). |

- Line weight is the hidden constraint. Ink lines in the scans have a fixed thickness; if one layer is scaled much more than another, or the camera pushes in far, line weights stop matching and the image stops looking like one page. Plan scene scale so every cut-out is used near its scanned size.
- Because the brief says it "must still look like the manuscript", the Kells and Pentiment route (redrawing in a style inspired by the source) is the wrong model; the Bayeux films, Gilliam and Joe Richardson (lifting the actual artwork and moving it) are the right one.

### Gaps
- No source analyses the Three Brothers sequence specifically against coloured (non-silhouette) artwork; the transfer table is my own reasoning.
- I did not find a maker's statement on vignette strength, flicker rate or depth-of-field settings used in the sequence.

## 3. Notable examples of animated medieval manuscripts and old illustrations: how were they made and what can be borrowed?

### Takeaway
There is a continuous tradition, from Reiniger's 1920s trick-table through Gilliam's cut-outs to 2026 museum films, of lifting flat historical artwork into layers and moving it with very few joints. The consistent lessons are: choose figures whose pose already exposes the limbs you need, hide the limits of cut-outs with slides, bounces and loops, keep the original surface, and let sound and timing do the acting.

### Cited Findings

Lotte Reiniger (silhouette film, 1919 onward)
- Figures were "cut out of black cardboard and thin lead, every limb being cut separately and joined with wire hinges"; backgrounds "cut from layers of transparent paper"; everything laid on a glass table with "a strong light from underneath" and the camera above, shot one frame per move; timing calculated against the measured soundtrack. — [Reiniger, Sight and Sound 1936, via BFI](https://www.bfi.org.uk/sight-and-sound/features/scissors-make-films-lotte-reiniger-creating-her-magical-animations)
- She devised "the first form of a multiplane camera" in 1923 to 1926, placing "backlit planes of glass in front of a camera" for a layered effect. — [Wikipedia, Lotte Reiniger](https://en.wikipedia.org/wiki/Lotte_Reiniger)
- "Twenty-four frames were shot for one second of action"; scenery was tracing paper "shaded from black to grey". — [World Encyclopedia of Puppetry Arts](https://wepa.unima.org/en/lotte-reiniger/)
- Image count for Prince Achmed is given as 300,000 by the Dresden museum blog and "some 250,000" over three years by Sterritt; complex figures needed 25 to 50 components. — [SKD Voices, 2025](https://voices.skd.museum/en/shadow-magic/); contradicted on the count by [Sterritt, Quarterly Review of Film and Video, 2020](https://www.tandfonline.com/doi/full/10.1080/10509208.2020.1732144)

Terry Gilliam (cut-out collage from old pictures, 1974 how-to)
- "The whole point of animation to me is to tell a story, make a joke, express an idea. The technique itself doesn't really matter. Whatever works is the thing to use. That's why I use cut-out. It's the easiest form of animation I know." — [Open Culture, quoting the 1974 Do-It-Yourself Film Animation Show](https://www.openculture.com/2020/11/terry-gilliam-reveals-the-secrets-of-monty-python-animations-a-1974-how-to-guide.html)
- From the programme itself (BBC Archive transcript): sources are "old pictures ... magazines ... books"; "with cutouts you can play around with scale a lot"; "you want to cheat as much as possible", so avoid walking on legs: "the camel's legs never moved they just simply slid across"; "a bouncing up and down movement ... very easy"; a figure that must bend is cut in three parts (lower part, torso, head); "be totally aware of the limitations of cutouts ... you do simple storylines, you do things with quick sudden movements"; black the cut edges with a marker or "you get little white flares"; shadows between stacked paper layers are a "terrible problem", reduced by high lights and pressing the pieces flat under glass; storyboard with seconds and sound effects per beat (three seconds for a cross, two for an entrance). — [BBC Archive, "1974: Terry Gilliam on cutout animation" (auto-transcript)](https://www.youtube.com/watch?v=LaG_EiFX7a0)
- The clip was originally broadcast 5 May 1974. — [BBC](https://www.bbc.com/videos/c9r67xnw19po)

The Bayeux Tapestry animations
- David Newton's "The Animated Bayeux Tapestry" was a Goldsmiths student project; the YouTube upload is 4:24 with 1.7M views; music and sound by Marc Sylvan. — [Potion Pictures on YouTube](https://www.youtube.com/watch?v=LtGoBZ4D4_E)
- Method: he "took a tracking shot (like a long pan, but along a straight axis) of the tapestry and animated it", for an assignment that only required him "to demonstrate that he had a command of motion graphics software". — [Lines and Colors, 2007](https://linesandcolors.com/2007/09/20/the-animated-bayeux-tapestry/)
- 2026, British Museum: Hocus Pocus Studio made three films of two to three minutes. "Figures and scenes are lifted directly from the embroidery and set in motion. Where the Tapestry has gaps, hand-drawn animation fills them, matched closely enough that the join isn't visible." Credits list one animator (Sze Hang Lo) with an animation director and art director. — [Hocus Pocus Studio](https://www.hocuspocus.studio/work/bayeux-tapestry-british-museum)
- 2026, BBC documentary: PeepShow deliberately did not animate the tapestry figures: "that is quite limited in animation terms as everyone can only move side to side"; they used charcoal and pastel instead. — [BBC media pack](https://www.bbc.com/mediacentre/mediapacks/secrets-of-the-bayeux-tapestry)

The Secret of Kells (2009, Cartoon Saloon)
- A real manuscript page was animated by layering: "the key role page was drawn and was originally a manuscript from a thousand years ago but an illustrator cleaned it up and pulled it apart in Blender so it could move." (The interview's "key role" appears to be a transcription of the Chi Rho page.) — [AWN, Tomm Moore](https://www.awn.com/animationworld/moore-illuminates-secret-kells)
- A "stained glass" effect of thicker outer lines was added digitally. — [AWN, Tomm Moore](https://www.awn.com/animationworld/moore-illuminates-secret-kells)
- Influences on translating a historical art style: Richard Williams' The Thief and the Cobbler ("how they used Persian art"), Samurai Jack, Michel Ocelot; medieval convention reused: "if a character was important they made him bigger; if they wanted to show him clearer they flattened him out". — [AWN blog, Tomm Moore, March 2010](https://www.awn.com/blog/tomm-moore-talks-secret-kells)
- Budget and prep: about six million euros; over 200 "scene illustrations" made up front as look targets. — [AWN blog](https://www.awn.com/blog/tomm-moore-talks-secret-kells); [T-Sky Magazine, 2016](https://tskymag.com/2016/02/tomm-moore-2/)

Pentiment (2022, Obsidian)
- Team of about 13 at peak; 157 rigged characters; "all our facial emotions are hand-drawn for each character and expression". — [Game Developer deep dive by Hannah Kennedy, Jan 2023](https://www.gamedeveloper.com/art/deep-dive-the-art-of-pentiment)
- Style brief: merge late-medieval painting with early-modern woodcut; Kennedy "broke down each art style ... piece by piece" (for example white applied over colour in paintings, dark outlines in woodcuts); Cartoon Saloon cited as an influence that "evokes the feeling of illuminated manuscripts but ... doesn't actually do that art style". — [Josh Sawyer lecture, Universitätsbibliothek Wien (transcript)](https://www.youtube.com/watch?v=eeVOHXvGswc)
- Animation is deliberately limited: the animator describes "limited animation" chosen to match the art style, and the interviewer and animator discuss the head or face as the "2.5D" part of the rig (the auto-transcript is garbled here, so treat the second point as approximate). — [Noclip, "How Pentiment is Animated" (auto-transcript)](https://www.youtube.com/watch?v=7WXU_1irNL0)
- They weighed "a more loyal-to-the-source-material type of look" and found "clarity and visibility" the main cost. — [GamesHub](https://www.gameshub.com/news/features/pentiment-interview-xbox-obsidian-entertainment-hannah-kennedy-art-director-34642/)

Museum and library projects
- British Library and Polonsky Foundation, "The Crane" (2019): designer-animator Charlie Minnion was given one bestiary illustration (Harley MS 4751) and its story; he built a moodboard from other images in the same manuscript plus textures, and "analysed some live action footage of a crane walking, to capture the key poses and motion". A second film (a whale) was commissioned. — [Charlie Minnion portfolio](https://www.charlieminnion.com/portfolio/british-library-the-crane/); [British Library Medieval Manuscripts blog](https://britishlibrary.typepad.co.uk/digitisedmanuscripts/illuminated-manuscripts/page/24/)
- "The Matter of Jerusalem" (2017), Shay Hamias with medievalist Anthony Bale, shown at the Bodleian beside the 15th-century manuscript: "The whole project was illustrated and animated in After Effects"; structural idea: "we leave the page and dive into the world of the margins". — [NERD Productions blog](https://blog.nerd.productions/2017/12/shay-hamias-animation-selected-bodleian-library-exhibition/)
- Bale's rationale: medieval manuscripts and animation "both condense time and space ... both can reveal metamorphosis and sudden change". — [Birkbeck Research Blog, 2017](https://research.blogs.bbk.ac.uk/2017/09/05/animating-medieval-manuscripts/)
- Bodleian social-media GIFs (2016 to 2017) by Adam Koszary: figures cut from manuscript pages and looped; "their animation brought them more attention than they ever would have if they remained static"; tools named are GIMP or Photoshop. — [The i Paper, 2017](https://inews.co.uk/culture/bodleians-social-media-hotbed-excellent-gifs-59037)
- Laura Aydelotte's animated GIFs from University of Pennsylvania manuscripts (2014), including marginal creatures from a 13th-century Bible. — [Gizmodo, 2014](https://gizmodo.com/flying-rocket-cats-and-others-come-alive-in-animated-m-1655548493)
- Suzie Hanna, "Darkness" (2024), an animation that "recreates the world of illuminated manuscripts"; the reviewer's own reference point was Monty Python and the Holy Grail. — [Moving Poems](https://www.movingpoems.com/filmmaker/suzie-hanna/)
- A list of ten animated shorts on medieval subjects, including the Bayeux film and a museum piece on restored medieval panel paintings. — [Medievalists.net, 2014](https://www.medievalists.net/2014/11/ten-great-animated-shorts-middle-ages/)

Joe Richardson (games built from cut-up Renaissance paintings: Four Last Things, The Procession to Calvary, Death of the Reprobate)
- Process: collect hundreds of paintings into folders by content (including "hands" and "cows"), "tinker for hours on Photoshop" to build coherent scenes, then "animating the pieces that can loop well". — [Point'n Think, 2024](https://www.pointnthink.fr/en/joe-richardson-interview-2/); [Unity blog, Aug 2026](https://unity.com/blog/immortal-john-triptych-joe-richardson-interview)
- Choosing figures by pose: his protagonist comes from Bosch's The Wayfarer because "an outside leg, an inside leg, an outside arm and an inside arm are all visible ... If someone is painted sitting with their legs crossed there is no way I'm going to get them walking. Or if one of their arms is covering their body, moving it will reveal a gaping hole in their chest." — [Game Developer Q&A, April 2020](https://www.gamedeveloper.com/design/q-a-remixing-renaissance-art-in-i-the-procession-to-calvary-i-)
- Consistency: he restricts sources to one school and period because "the style and content is actually fairly uniform". — [Game Developer Q&A](https://www.gamedeveloper.com/design/q-a-remixing-renaissance-art-in-i-the-procession-to-calvary-i-)

### Inferences
What to borrow for the Voynich piece:
- From Reiniger: joint only at shoulders, hips, neck; layer translucent material for depth; plan motion against the soundtrack first.
- From Gilliam: slide and bob the bathing figures instead of making them walk or swim realistically; play with scale; quick, sudden moves read better than slow graceful ones; darken cut edges (digitally: a one or two pixel inward choke or edge tint so no pale halo shows).
- From Richardson: audit the nymph figures before designing the montage. Pick figures whose arms are clear of the torso and whose legs are hidden by water (the pools conveniently hide the lower body, which removes the hardest rigging problem). Reject figures that would leave a hole when a limb moves.
- From Newton's Bayeux film: a single lateral tracking shot along the artwork with small looping actions is enough to feel alive, and it was achievable by one student.
- From Hocus Pocus: where the source has gaps (the area behind a lifted plant or figure), fill by hand in matching style so "the join isn't visible", and keep motion slightly stiff.
- From Kells: precedent for pulling a real manuscript page apart into layers in Blender.
- From Hamias: the move "leave the page and dive into the margins" is a ready-made transition idea between scenes.
- A single-source manuscript gives the stylistic uniformity Richardson has to work for.

### Gaps
- No technical breakdown (software, rigging method, frame rate) was found for the 2026 Hocus Pocus Bayeux films or for David Newton's original beyond "motion graphics software".
- I did not find a Getty-produced animated-marginalia film with a making-of; the only Getty link found is that Pentiment's art director studied a Getty illuminated-manuscript exhibition.
- Which tool Pentiment's character rigs were built in was not confirmed from the sources opened (the Game Developer article was only partly read).
- No example was found of the Voynich Manuscript itself animated professionally; this was not searched for specifically.

## 4. The standard solo-creator workflow for 2.5D parallax and cutout animation from a flat scan (tools, versions, prices, learning curve)

### Takeaway
The workflow is the same in every tool: cut the scan into transparent layers, repaint what was behind them, place the layers at different depths, rig the few parts that must bend, move a camera through them, then add shadow, texture and light. As of December 2026 the practical choices for one person are After Effects with the free Duik Ángela (most tutorials, USD 22.99 a month), Moho Pro 14.5 (best bitmap rigging and wind, USD 399.99 once), or Blender 5.3 (free, scriptable, real camera and depth of field). Spine, Rive, Cavalry and Toon Boom Harmony can do it but are aimed at games, interactive UI, procedural motion design and studio pipelines respectively.

### Cited Findings

The canonical steps
- Photoshop: separate the image into foreground, midground and background layers; cutting leaves holes, so "use the clone tool to paint over the holes"; save as PSD. After Effects: import the PSD as a composition, make layers 3D, push the background back in Z and scale it up, add a camera, keyframe a subtle move, enable depth of field, then precompose a layer and use the Puppet tool to animate a figure. — [Liam Bauckham tutorial](https://liambauckham.com/how-to-animate-a-still-photo-with-after-effects/)
- The same pipeline taught in 2026 with generative fill: "Photoshop Cutouts and Generative Fill", then After Effects 3D layers in Z-space, cameras, depth of field, wiggle expressions, colour correction and grain; 7 lessons, 1 h 6 min. — [Domestika course, Darwin Pacheco](https://www.domestika.org/en/courses/6360-parallax-animation-with-ai-and-after-effects)
- Camera rule: pan and zoom do not create parallax because the camera does not change position; "use truck or dolly in or out to create a stronger sense of depth". — [PolyPaint Blender 2D tutorial (transcript)](https://www.youtube.com/watch?v=-gCgqZ07Di4)

Layer separation and background fill
- Photoshop: Select Subject, Content-Aware Fill and Generative Fill are the built-in route for lifting a subject and rebuilding what was behind it. — [awesome-image-to-layer list](https://github.com/s07811005141-lang/awesome-image-to-layer)
- Qwen-Image-Layered (released 19 Dec 2025, Apache 2.0) decomposes one image into multiple RGBA layers with the occluded background already filled; runs via diffusers; can export PSD. — [QwenLM/Qwen-Image-Layered on GitHub](https://github.com/qwenlm/qwen-image-layered)
- Its practical limits: layer count 2 to 8; "over 57GB of model weights"; about USD 0.03 per run on Replicate; a free Hugging Face Space exists; faint shadow remnants appear in the reconstructed background. — [DataCamp tutorial, Jan 2026](https://www.datacamp.com/tutorial/qwen-image-layered)
- Recommended input size is 640 px, 1024 px for high-resolution output, and the model regenerates the full image as well as the layers; the ComfyUI docs advise checking that the stacked layers reproduce the original. — [ComfyUI docs](https://docs.comfy.org/tutorials/image/qwen/qwen-image-layered)
- Segmentation alone (SAM) gives masks and leaves a hole; it needs an inpainting model for the background. — [DataCamp tutorial](https://www.datacamp.com/tutorial/qwen-image-layered)
- LaMa inpainting limits measured by one tool author: objects covering about 4% of the area "filled cleanly", while those covering 17 to 22% "came back as a smear"; advice is to select a little more than the object, shadow included. The same project (OpenLayer, MIT, beta) exposes SAM 3.1 "Select by Text", background removal and an experimental "Unflatten" inside Photoshop via a local ComfyUI, needing a GPU with 8 GB or more of VRAM. — [MehranMarxian/OpenLayer](https://github.com/MehranMarxian/OpenLayer)
- Practical advice: "Check the filled background at 100% zoom; soft shadows and gradients are where it slips" and "Split only what you plan to animate". — [LayerGrab on DEV, 3 Dec 2026](https://dev.to/layergrab/how-to-turn-a-flat-poster-into-editable-layers-without-redrawing-it-4042)
- Python packages on PyPI (checked directly, 6 Dec 2026): rembg 2.0.89 (MIT, background removal, uploaded 4 Dec 2026); IOPaint 1.6.0 (inpainting, last upload March 2025); depthflow 1.0.1 (AGPL-3.0, "Images to 3D parallax effect videos", uploaded Aug 2026). — [rembg](https://pypi.org/project/rembg/); [IOPaint](https://pypi.org/project/IOPaint/); [DepthFlow](https://pypi.org/project/depthflow/)

After Effects with Duik
- Price: USD 22.99 a month on an annual commitment, USD 34.49 month to month, USD 263.88 prepaid for a year. — [LottieFiles tool roundup, 1 July 2026](https://lottiefiles.com/blog/design-guides-and-tips/best-motion-design-tools-ranked-by-use-case)
- Duik Ángela is the 17th version of Duik, "completely free and open source", with IK, bones, controllers, automations ("wiggle, spring, bounce, swing, wheel, looper, blink, and even walk and run cycles") and camera controls; Adobe's own community manager notes "a bit of a learning curve. The first time can feel overwhelming." — [Adobe Community, 12 June 2026](https://community.adobe.com/announcements-527/free-resource-duik-angela-the-industry-standard-for-rigging-and-animation-in-after-effects-1627639); [duik.org](https://duik.org/)
- The free official video guide is 5 h 07 min, includes chapters on "Pins, Puppet tool, and Bézier paths" and 2D/3D camera tools, and warns: "It is not a good idea to learn Duik if you don't already know After Effects well enough!" — [RxLaboratorio](https://rxlaboratorio.org/rx-tutorial/duik-17-user-guide/)
- Sway loop for a cut-out: move the anchor point to the base of the piece, keyframe a few degrees of rotation out and back, add the expression `loopOut()`. — [Mike Murphy tutorial](https://mikemurphy.ai/tutorials/cutout/)
- Stepped "handmade" timing: Posterize Time on an adjustment layer at about 8 fps over a paper texture driven by `wiggle(100, 1500)`. — [Creation Effects, Oct 2026](https://www.creationeffects.com/post/how-to-make-a-stop-motion-paper-texture-animation-in-after-effects)
- A commercial paper-cutout template exposes the same ingredients: turbulent displace on edges ("You don't want it to look too perfect"), shadows and bevels, animated paper texture that can cross-fade instead of changing every frame, and a low frame rate of "anywhere from 5 to 10". — [Creation Effects video (transcript)](https://www.youtube.com/watch?v=ycLHZw31mgQ)
- Real shadows between layers: make layers 3D, offset them in Z, add a point light and enable Casts Shadows. Caveat: Posterize Time on a layer breaks this, since the shadow keeps moving every frame and the layer stops receiving shadows; set the whole composition's frame rate instead. — [Rich Armstrong, Skillshare class transcript](https://www.skillshare.com/en/classes/synthetic-stop-motion-in-after-effects-quick-and-easy-techniques-for-hand-made-animations/384542156)
- Paper warp and edge: use a paper-texture layer as the source of two Displacement Map effects on the artwork, plus Turbulent Displace on the edge; animating the evolution "typically adds far too much action and confusion". — [iaian7, Dynamic Paper Cutouts](https://iaian7.com/aftereffects/DynamicPaperCutouts)
- Ever-changing cut edge: wiggle paths with posterised time in the expression so the edge changes at a low rate (Ben Marriott's method). — [Lesterbanks, 2020](https://lesterbanks.com/2020/02/an-easy-way-to-get-a-paper-cutout-stop-motion-look-in-ae/)
- Fake drop shadow without 3D lights: duplicate the layer, crush to black with Curves, Gaussian blur, place underneath. — [Miles Rose tutorial, 2017](http://milesrose.net/design/2017/01/06/paper-cutout-texture/)

Moho
- Current installer is Moho 14.5.1 "as of November 16, 2026", free for Moho 14 owners. — [Moho store](https://moho.lostmarble.com/pages/buy)
- Prices: Moho Pro 14 USD 399.99, Moho Debut 14 USD 59.99, perpetual licences; a 40% Black Friday code was showing on the store when read. — [Moho collections page](https://moho.lostmarble.com/collections)
- Relevant Pro features: PSD import with all layers, automatic mesh creation and quad meshes for bitmaps ("Bringing your bitmap illustrations, pictures and vector drawings to life"), Smart Bones, Curvers for bending images, particles, Wind dynamics with control of "strength, direction and turbulence", and "3D camera, Depth of Field, Depth Shifting ... to easily create multiplane scenes". Debut limits PSD import to 10 layers and has only limited meshes, Curvers and Smart Bones. Vendor claim on learning curve: "You can rig your own characters in minutes." — [Moho Pro 14 product page](https://moho.lostmarble.com/products/moho-pro-14)
- Windows and macOS only. — [iTechGuides review, checked 21 Sept 2026](https://www.itechguides.com/products/moho/)

Spine
- Essential USD 69 (no meshes), Professional USD 379, one-time, all future updates; the free trial cannot save or export; exports include GIF, PNG, AVI and QuickTime video. — [Esoteric Software purchase page](https://esotericsoftware.com/spine-purchase)
- Current version line is 4.3; runs on Windows, Mac and Linux; PSD layers import as attachments. — [Rive's Rive vs Spine comparison, checked 28 Oct 2026](https://rive.app/rive-vs-spine)

Rive
- Free plan includes the editor; runtime exports carry a splash screen. Cadet is USD 9 per seat a month billed yearly (USD 17 monthly), Voyager USD 32 (USD 49 monthly). — [Rive pricing](https://rive.app/pricing); [Rive docs, pricing](https://rive.app/docs/account-admin/pricing)
- Video export (H.264, WebM, GIF, PNG sequences) is "rendered in the cloud on paid plans". — [Rive vs Spine](https://rive.app/rive-vs-spine)
- Rive now ships a CLI aimed at coding agents ("Your coding agent can build and test on your machine as much as it wants, for free"). — [Rive pricing](https://rive.app/pricing)

Cavalry
- Canva acquired Cavalry on 24 Feb 2026; Cavalry 2.7 (16 April 2026) made all former Pro features free for individuals; a free Canva account is required; macOS and Windows. — [LottieFiles roundup, July 2026](https://lottiefiles.com/blog/design-guides-and-tips/best-motion-design-tools-ranked-by-use-case)
- Conflict: one pricing tracker still lists a free Starter tier capped at 1920 x 1080 and a Professional tier at USD 16 a month billed annually, "verified Oct 2026" against the old scenegroup.co pricing page. Three other 2026 pages agree it is free for individuals. — [Toolradar](https://toolradar.com/tools/cavalry/pricing); contradicted by [TechYorker, Sept 2026](https://techyorker.com/compare/cavalry-vs-toon-boom-harmony/) and [Charmotion, Nov 2026](https://charmotion.app/guides/best-animation-software)

Toon Boom Harmony
- Subscription prices: Essentials USD 31 a month or USD 259 a year; Advanced USD 79 a month or USD 606 a year; Premium USD 143 a month or USD 1,161 a year. The feature table lists bone deformers and a Z-axis multiplane camera; curve and mesh deformers, node view and all effects are named as Premium features. — [Toon Boom store](https://shop.toonboom.com/en/products/harmony)
- A November 2026 roundup gives the current version as Harmony 27.1 with a 14-day trial. — [Charmotion](https://charmotion.app/guides/best-animation-software)

Blender (image planes, Grease Pencil, add-ons)
- Blender 5.3 was released 10 November 2026; 5.2 LTS on 14 July 2026; 5.1 on 17 March 2026. — [blender.org release list](https://www.blender.org/download/releases/)
- The old "Import Images as Planes" add-on is now a built-in operator: Add > Image > Mesh Plane. It imports one or many images, sets a Shadeless or Emission material so scene lights do not alter the art, uses the alpha channel, can "Scale to Camera Frame", and can offset multiple planes along an axis by a set distance. — [Blender 5.3 Manual, Mesh Plane](https://docs.blender.org/manual/en/latest/modeling/meshes/import_images_as_planes.html)
- Depth trick: put the 3D cursor at the camera, set it as pivot and scale a plane; it moves nearer or farther while looking identical in frame. Set the view transform to Standard for true image colours. — [PolyPaint tutorial (transcript)](https://www.youtube.com/watch?v=-gCgqZ07Di4)
- Cut-out rigging in Blender: export each Krita layer as a PNG, import as planes, offset in depth, subdivide each plane, add an armature with deformation bones and matching vertex groups, then control bones with Copy Transforms constraints. — [Sketchy Squirrel, "Blender 2D Cut-Out Animation" (transcript)](https://www.youtube.com/watch?v=ChqSqDGCTRA)
- A 2025 written guide covers exporting sequentially named layers from Krita so Blender imports them in stack order with a preset offset. — [The Art Squirrel, July 2025](https://theartsquirrel.com/4283/2d-cutout-animation-in-blender/)
- Frame By Plane, an add-on on Blender's official extensions site (v9.0.1, 1 Dec 2026), is built for exactly this: it imports images, folders and layered PSD files as "rigged planes", has a Cutout Plane type, multiplane setup with generated camera and depth distribution, Geometry Nodes deformers including Wind and Mesh Wiggle, image effects including Vignette, Grain and "Paper Fibers", and names "Lotte Reiniger's silhouettes, the Disney multiplane camera" as its roots. The listing shows compatibility with Blender 5.2 LTS and says it is under active development: "Back up important .blend files before major updates." — [Blender Extensions, Frame By Plane](https://extensions.blender.org/add-ons/frame-by-plane/)

### Inferences
Which technique fits each scene (inference, combining the findings above):

| Scene | Core technique | Layers and rigging | Motion | Finishing |
| --- | --- | --- | --- | --- |
| 1. Garden of manuscript plants (about 8 to 9 s) | Multiplane 2.5D with a slow dolly-in plus slight truck | 4 to 6 depth bands of plant cut-outs on vellum; each plant on its own plane; two or three hero plants split into stem, leaves, flower | Rotation sway pinned at the root with looping, each plant offset in phase and period; leaf tips bent with puppet pins, a mesh or a wind deformer; camera on every frame | Contact shadows on the vellum; one or two out-of-focus foreground plants passing the lens; thin vellum "paper fog" planes between bands; shallow depth of field |
| 2. Bathing "nymphs" montage (about 10 to 12 s) | Limited cut-out puppet animation, mostly locked or gently pushing camera | Each figure: head, torso, two arms, cut at shoulders and neck; lower body left under the water line; pool wash as its own layer under and over the figures | Bob, slide, lean, arm raise, splash, pass an object; stepped at 10 to 15 poses a second; four to six beats of about 2 s each | Water: a displacement or wave ripple restricted to the green wash, stepped at the same low rate; small ink-line ripple rings; keep outlines un-warped |
| 3. Sky of zodiac emblems, sun, moon, stars, then title (about 9 to 10 s) | Vertical tilt or crane up through layers, ending on a held frame | Zodiac roundels, sun, moon and star clusters as separate planes at several depths; title as its own plane | Slow rotation of circular diagrams about their centres; stars twinkle by stepped opacity or scale; sun and moon drift; camera eases to a stop | Candle flicker and vignette strongest here; title appears as if inked onto the vellum; hold the final frame 2 s or more |

- The garden-to-pool and pool-to-sky transitions should be in-camera: let a foreground plant wipe the frame into the pool, and tilt up from the water through vapour or foliage into the sky. This follows Hibon's "discover things within other things".
- Layer separation is the largest block of labour and the main quality risk. For ink-and-wash on vellum, automatic decomposition (Qwen-Image-Layered at 640 to 1024 px) is too low in resolution to be the final asset, but its output is useful as a first mask and as a guide to what the hidden background should look like. Final cut-outs should be made at scan resolution with manual or SAM-assisted masks, and holes filled by cloning real blank vellum from the same folio, which will look more authentic than generated fill. The LaMa result (clean at about 4% of the area, smeared at about 20%) suggests lifting small elements off a page rather than large ones, or accepting hand repair for large ones.
- Tool choice by profile: (a) someone who already knows After Effects should use it with Duik; (b) someone starting from zero who wants the least rigging friction on bitmap art should look at Moho Pro, whose wind dynamics and automatic meshes map directly onto swaying plants and bending figures; (c) someone who wants zero cost and an AI agent writing the scene should use Blender, where every step above is scriptable and Frame By Plane covers the multiplane and wind parts in the interface.
- Spine Essential lacks meshes, so bending plants would need Professional (USD 379); Rive's video export needs a paid plan and cloud rendering; Harmony's mesh deformers are in the USD 143 a month tier. None is good value for a single 30-second film.
- DepthFlow-style depth-map parallax (one image plus an estimated depth map) is fast but treats the page as a relief surface; it cannot make plants sway or figures move, and on flat line art the estimated depth is likely to be arbitrary. It is at most a quick previsualisation tool here. This is my assessment, not a tested result.

### Gaps
- After Effects' current version number was not confirmed; only pricing was sourced, and from third-party pages (Adobe's own pricing page returned no readable price).
- No independent 2026 review was found comparing learning time across these tools for bitmap cut-out work; learning-curve statements above are vendor claims or single-author opinions.
- Whether Frame By Plane already runs on Blender 5.3 (released 10 Nov 2026) is not stated on its listing, which shows 5.2 LTS.
- Toon Boom's page text does not show which tier each tick mark belongs to for bone deformers and multiplane camera; the roundup's "Harmony 27.1" was not verified on Toon Boom's own site.
- No tutorial was found that specifically covers ripple on a painted water wash in a cut-out style; the water approach in the table is inferred from general displacement techniques.
- Qwen-Image-Layered, SAM 3 and LaMa were not tested on manuscript scans in this research.

## 5. Free or cheap options and their suitability for a 30-second piece by one person with AI coding help

### Takeaway
Blender is the strongest free option for this job because it has a real camera, depth of field, image planes with alpha, bones and deformers, and can be built and rendered entirely from Python scripts that an agent writes and checks frame by frame. DaVinci Resolve's free Fusion page and the code-driven Remotion are workable seconds; Krita is best as the cut-and-repaint tool that feeds them; OpenToonz, Synfig and Glaxnimate can each do parts of the job but cost more learning time than they return on a single short film.

### Cited Findings

What an AI coding agent needs from a tool
- "A framework is only usable if it gives the agent four things: scenes as plain text it can write and diff, a render that runs from one command with no window, frames that come out the same on every run, and single-frame renders it can open and inspect." The same author found Blender, Godot, Three.js and Motion Canvas (rendered through Revideo) passed, and that "An agent cannot watch a video; it only sees frames it renders and opens", so the working loop is to render a still per beat and contact sheets with frame numbers. — [Luciano Nery, "Teaching a coding agent to animate", 20 Oct 2026](https://lucianonery.dev/blog/agentic-animation-study)
- Version drift is a real cost: "Blender 5.x removed Action.fcurves; keyframe curves now live in a channelbag per action slot", found only by running the guides against Blender 5.2.2. — [Luciano Nery](https://lucianonery.dev/blog/agentic-animation-study)

Blender
- Free under the GPL; "What you create with Blender is your sole property"; a community Blender MCP server (MIT, about 31,500 stars) lets a model drive the desktop app. — [AgentGid guide, updated 30 Nov 2026](https://agentgid.com/guides/motion-design-studio-20-open-source-repos-checked/)
- Blender 5.1 moved to Python 3.13; 4.5 LTS is supported to July 2027. — [Habr, Blender 5.1 release note, March 2026](https://habr.com/en/articles/1011490/)
- Described by one comparison as having "the steepest learning curve" of the code-capable options. — [CurvG, checked Nov 2026](https://curvg.com/manim-alternative)

DaVinci Resolve (free) with Fusion
- The free version includes the Fusion node compositor; it handles 8-bit formats up to 60 fps and up to Ultra HD 3840 x 2160; DaVinci Resolve Studio 21 costs USD 295; whether free exports are watermarked was not stated on the pages that author read. — [Studio Dive, checked 23 Nov 2026 (Japanese)](https://studiodive.info/archives/9729)
- Fusion's stable release is 21.0.2 (2 July 2026); Fusion has had external Python scripting since 5.2 and Python 3 support since version 18; it is freeware, not open source. — [Wikipedia, Blackmagic Fusion](https://en.wikipedia.org/wiki/Digital_Fusion)

Krita
- Krita 5.3.5 was released 25 November 2026; Krita 5.3.0 and 6.0.0 were released together on 24 March 2026, with 5.3 recommended "for real work". — [Krita release notes](https://krita.org/en/release-notes/); [Krita 5.3.0 announcement](https://krita.org/en/posts/2026/krita-5.3.0-released/)
- Krita has a built-in script to export each layer as a separate PNG (Tools > Scripts > Export Layers), which is the hand-off used in Blender cut-out tutorials. — [Sketchy Squirrel (transcript)](https://www.youtube.com/watch?v=ChqSqDGCTRA)

OpenToonz
- Version 1.8.0 was released 19 June 2026; nightly builds continue (4 Dec 2026). — [OpenToonz releases on GitHub](https://github.com/OpenToonz/OpenToonz/releases)
- BSD-3-Clause; official builds for Windows and macOS only; xsheet and timeline, raster and vector, node-based effects; Creative Bloq is cited as saying it "is not user-friendly" and that some documentation is only in Japanese. — [Build for People roundup, 27 Oct 2026](https://buildforpeople.dev/articles/best-open-source-video-editors)

Synfig Studio
- GPL v3; "Full-featured bone system allows to create cutout animation using bitmap images", with a Skeleton Distortion layer for deforming bitmaps; 50+ layer types; parameters linkable by expressions. — [synfig.org](https://www.synfig.org/)
- Stable is 1.4.5 (May 2024); 1.5.5 (March 2026) is the development build, though GitHub marks it latest; "The interface shows its age". — [Build for People](https://buildforpeople.dev/articles/best-open-source-video-editors); [ExodeUI roundup, Dec 2026](https://www.exodeui.com/best-open-source-animation-software/); [Synfig releases](https://github.com/synfig/synfig/releases)

Glaxnimate
- Vector motion tool under KDE, 0.6.0 stable (March 2026); exports Lottie, animated SVG, GIF, WebP; Python scripting; "Limited feature set". — [ExodeUI roundup](https://www.exodeui.com/best-open-source-animation-software/)

Cavalry (free, closed source)
- Free for individuals since 2.7 (April 2026), exports MP4, GIF and Lottie; aimed at procedural and data-driven motion, "not the right starting point for a designer learning motion for the first time". — [LottieFiles roundup](https://lottiefiles.com/blog/design-guides-and-tips/best-motion-design-tools-ranked-by-use-case)

Code-driven video frameworks
- Remotion 4.0.546 (23 Nov 2026): React components, each frame screenshotted by headless Chrome and encoded by FFmpeg; "free up to 3 people, a company licence from 4". HyperFrames 0.9.86 (Apache-2.0): HTML and CSS with a seekable GSAP animation captured by headless Chrome. Motion Canvas 3.17.2 (MIT) has had no release since Dec 2024; Revideo 0.11.0 (MIT, July 2026) is its headless fork. Manim 0.22.1 (MIT) is for mathematics. — [ultrafast guide, data as of 24 Nov 2026](https://ultrafast.mov/guides/motion-graphics-with-code/index.md)
- Remotion publishes 12 official Agent Skills for Claude Code and other agents (`npx skills add remotion-dev/skills`); no official agent tooling was found for Motion Canvas. — [Metavert comparison, 24 Oct 2026](https://metavert.io/compare/remotion-vs-motion-canvas)
- Remotion is source-available, not open source, by its own FAQ; a paid seat is "$25/month per person who writes Remotion code themselves or using agentic coding tools" once an organisation has four or more people. Theatre.js had no commit to its default branch after 14 Aug 2024. — [Capital and Compute, 20 Sept 2026](https://capitalandcompute.net/blog/best-open-source-ai-video-tools/)

### Inferences
Suitability ranking for this specific 30-second film (my assessment):

| Tool | Cost | Fit | Why |
| --- | --- | --- | --- |
| Blender 5.2 LTS or 5.3 | Free | Best | Image planes with alpha, true camera parallax and depth of field, lights and soft shadows, armatures and wave or lattice deformers for sway, compositor for vignette, flicker and grain. Fully scriptable and renderable headless, which suits an agent: it can place planes, keyframe the camera, render single frames and inspect them. Risk: the agent's memory of the Python API may predate 5.x changes, so pin a version and test each script. |
| Remotion (or HyperFrames) | Free for an individual | Good for scenes 2 and 3, adequate for 1 | Layers are transparent PNGs positioned with CSS 3D transforms; sway, bob, twinkle and stepped timing are a few lines of code; deterministic renders; official agent skills. Weak points: no physically based depth of field (blur must be faked per layer) and mesh-bending a bitmap needs SVG filters, canvas or WebGL work. |
| DaVinci Resolve free (Fusion) | Free | Good | Real 3D compositing space with image planes and camera, plus editing, grade and audio in one app. Node workflow is unfamiliar to most beginners, and agent-driven scripting is less well trodden than Blender's. |
| Krita | Free | Supporting role | Use for cutting layers, cloning vellum into holes and exporting layer PNGs. Its animation tools are frame-by-frame drawing, which is the wrong model for moving scanned cut-outs through a camera. |
| Synfig | Free | Possible | Bones and skeleton distortion on bitmaps do exist, but the stable build dates from 2024 and the interface is dated; no multiplane camera with depth of field. |
| OpenToonz | Free | Possible | Has a multiplane camera stand and mesh deformation, but is built for drawn studio animation and is widely described as unfriendly. |
| Glaxnimate | Free | Poor | Vector and Lottie tool; not meant for high-resolution bitmap cut-outs or camera depth. |
| Cavalry | Free for individuals | Possible | Powerful for the sky scene (duplicated stars, rotating wheels, procedural twinkle), less natural for bitmap puppet rigs. |
| Moho Debut 14 | USD 59.99 | Limited | Ten-layer PSD cap and limited meshes are tight for a multi-plant garden; Pro at USD 399.99 removes the limits. |

- A hybrid is realistic for one person with an agent: Krita or Photoshop for cut-outs; a Python script (rembg or SAM masks, then manual clean-up) to batch-export layers with consistent naming; Blender scripted by the agent for the three camera scenes; ffmpeg for assembly, audio and the X-ready encode.
- If the user has no 3D experience and wants to direct by eye instead of by code, After Effects for one month (USD 34.49 without commitment) plus the free Duik is the cheapest route with the most tutorials.

### Gaps
- I found no documented case of an AI agent producing a multiplane cut-out film from scanned artwork end to end; the agent-suitability ranking extrapolates from general agent-animation write-ups.
- Fusion's 2.5D node workflow (ImagePlane3D, Camera3D, Renderer3D) was not sourced from a tutorial in this pass; its suitability rating rests on general product descriptions.
- OpenToonz's mesh (plastic) tool and multiplane camera were not verified against current documentation; one page describing them looked like an unofficial site and was not used.
- Remotion's licence page itself was not opened; terms above come from three third-party pages that agree with one another.

## 6. Frame rate, shot length and transition choices for a 30-second, three-scene piece

### Takeaway
Master at 30 fps (X's recommended rate) or 24 fps with the camera moving on every frame, and step only the cut-out elements down to roughly 8 to 15 poses a second; that is the arrangement Framestore tried and the one animation practice recommends when a camera is moving. The Three Brothers model argues for one continuous flowing move with hidden transitions in place of cuts, and X viewing habits argue for something already alive in the first one to three seconds and a title that reads with the sound off.

### Cited Findings

How the reference paces itself
- 2 min 40 s presented as "a single flowing shot" with no cuts, floating cameras and soft transitions; Hibon did not want to "disrupt" the narration's rhythm "with cutting". — [Digital Media World](https://www.digitalmediaworld.tv/in-depth/harry-potter-and-the-deathly-hallows-the-tale-of-the-three-brothers); [vfxblog](https://vfxblog.com/2017/02/22/tale-of-three-brothers-director-ben-hibon-on-his-next-creative-adventures-at-luma-pictures/)
- AWN's summary of the brief: Reiniger's rigidity plus "the modern aesthetic of the single flowing shot". — [AWN, 23 Nov 2010](https://www.awn.com/vfxworld/winding-down-penultimate-potter)
- Twos were abandoned for everything except the bridge because the moving camera caused "excessive strobing". — [Framestore case study](https://www.framestore.com/work/tale-three-brothers-harry-potter)

Ones, twos and camera moves
- Standard guidance: "It is dangerous to animate on double frames during a table move 'pan' and/or camera track ... These moves are usually done on single frames for smoothness and the combination of doubles and singles can produce effects of 'jitter.'" — [Whitaker, Halas and Sito, Timing for Animation, 3rd ed. (chapter abstract)](https://www.taylorfrancis.com/chapters/mono/10.1201/9781003139706-32/single-frames-double-frames-ones-twos-harold-whitaker-john-halas-tom-sito)
- Spider-Verse arrangement: characters on twos, but "the camera and background elements needed to be rendered on ones, to make the film feel smooth". — [Escape Studios Animation Blog, 2020](https://escapestudiosanimation.blogspot.com/2020/08/how-to-render-animation-on-twos.html)
- After Effects practice: build stepped animation in a half-rate comp nested in a full-rate master with "Preserve frame rate when nested"; "Keep camera moves on ones in the master"; a character on twos over a background also moving on twos strobes. — [Mustafa Zuhuri, Oct 2026](https://zuhuri.com/learn/stories/frame-by-frame-animation/)
- A user animating paintings at 12 fps found the parallax camera "pretty jittery"; the accepted fix was to keep the artwork at 12 and put the camera in a 24 fps comp, as in classic multiplane work where characters are shot twice per drawing and backgrounds move every frame. — [Adobe Community thread, 2019](https://community.adobe.com/questions-529/fps-problem-during-a-camera-motion-73791)
- At 30 fps, ones, twos and threes give 30, 15 and 10 new images a second; a 24 fps (or higher) master "lets you mix: drawings on twos, and smooth tweens and camera moves on ones". — [Animperia, Oct 2026](https://animperia.com/learn/animating-on-twos)
- Paper cut-out tutorials use lower rates still for the handmade feel: 5 to 10 fps, 8 fps, 10 fps. — [Creation Effects video](https://www.youtube.com/watch?v=ycLHZw31mgQ); [Creation Effects blog](https://www.creationeffects.com/post/how-to-make-a-stop-motion-paper-texture-animation-in-after-effects); [Rich Armstrong, Skillshare](https://www.skillshare.com/en/classes/synthetic-stop-motion-in-after-effects-quick-and-easy-techniques-for-hand-made-animations/384542156)
- Gilliam planned cut-out beats in whole seconds on the storyboard, with sound effects written under each (about three seconds for a figure to cross, two to enter). — [BBC Archive transcript](https://www.youtube.com/watch?v=LaG_EiFX7a0)

X delivery constraints that affect these choices
- Organic video: recommended 1280 x 720 (landscape), 720 x 1280 (portrait) or 720 x 720 (square); 0.5 to 140 seconds; up to 512 MB; frame rate 30 or 60 fps. — [Sprout Social specs guide, 3 Dec 2026](https://sproutsocial.com/insights/social-media-video-specs-guide/)
- Technical limits as relayed from X's developer guidance: frame rate 60 fps or less; H.264 High Profile; AAC LC audio; minimum video bitrate 5,000 kbps; progressive scan; 4:2:0; no open GOP. — [Evolved Office help page](https://help.evolvedoffice.com/en/article/video-requirements-for-each-social-platform)
- Conflict on maximum resolution: one guide says uploads up to 1920 x 1200 are accepted and anything above 1920 x 1080 is downscaled; the API-oriented page says dimensions must be between 32 x 32 and 1280 x 1024. — [BuzzVoice, Aug 2026](https://buzzvoice.com/blog/how-long-can-twitter-videos-be); contradicted by [Evolved Office](https://help.evolvedoffice.com/en/article/video-requirements-for-each-social-platform)
- Viewing behaviour claimed by marketing guides (not X primary data): autoplay is muted; "15 to 30 seconds is the algorithm's comfort zone"; the first three seconds decide whether the scroll stops; put large text or a visual pattern break in frame one. — [BuzzVoice](https://buzzvoice.com/blog/how-long-can-twitter-videos-be); [SupaBird, Aug 2026](https://supabird.io/articles/twitter-video-best-practices)
- An audio track is required even for silent videos, and HEVC uploads are rejected by the web uploader, per the same guide. — [BuzzVoice](https://buzzvoice.com/blog/how-long-can-twitter-videos-be)

### Inferences
- Frame-rate recipe: a 30 fps master. Camera, depth of field, vellum fog planes and light flicker update every frame. Cut-out motion is stepped: plants on twos (15 a second) so sway stays soft; bathing figures on threes (10 a second) for a puppet feel; water ripple and paper boil on threes or fours. If the montage has a locked camera, the whole of scene 2 can be stepped harder without strobing, which is exactly the condition under which Framestore's bridge kept its twos. A 24 fps master with twos and threes (12 and 8 a second) is equally valid and X accepts it; 30 simply matches X's recommendation and divides more cleanly.
- Shot count: three scenes joined by two in-camera transitions, so the film reads as one continuous move, with the only true cuts inside the nymph montage, where quick changes are the point. A plausible timing sheet (to be adjusted to music):

| Time | Content |
| --- | --- |
| 0.0 to 1.0 s | Open already in motion: a foreground plant sways past the lens, vellum visible; no slow fade from black, no logo |
| 1.0 to 9.0 s | Continuous dolly through the garden layers |
| 9.0 to 10.0 s | Foreground leaf or wash wipes the frame; camera arrives at the pool |
| 10.0 to 20.0 s | Nymph montage: four to five beats of about 2 s, either as cuts on the music or as a drift from pool to pool |
| 20.0 to 22.0 s | Tilt up from the water through vapour or foliage into the sky |
| 22.0 to 27.0 s | Sky: zodiac wheels turning, stars twinkling, sun and moon drifting; camera eases to rest |
| 27.0 to 30.0 s | Title "Shekhinah: The Divine Feminine" settles on the vellum and holds |

- Beats of about two seconds match both Gilliam's storyboard timings and what limited cut-out motion can carry; a slide, bob or arm raise reads in one to two seconds and gets dull after three.
- Because most X views start muted, the title and any key text should be burned in and held long enough to read (two to three seconds), and the first frame should already show the manuscript come alive.
- Loop consideration: all sway, ripple and twinkle cycles should be short loops (2 to 4 s) with different periods per element so repetition is not visible within a 9-second scene.
- Aspect ratio follows from the artwork: the plant and zodiac pages are portrait folios, which suits 9:16 or 1:1 on mobile feeds, while a lateral garden dolly suits 16:9. This choice should be made before layers are cut, since it fixes how much of each folio is needed.

### Gaps
- No source gives a tested "best" frame rate or shot length for storybook-style animation on X; the timing sheet is a proposal, not a finding.
- X's own help pages were not opened directly; specs are relayed by third-party guides dated August to December 2026, and they disagree on the maximum resolution.
- Whether X's sensitive-media rules or automated filters would label the manuscript's small nude bathing figures was not researched; this could affect reach and should be checked before publishing.
- The engagement figures in the marketing guides (for example the share of muted views) are unsourced in those guides and were left out.
