# Concept
A single flat image of a first-generation 3D render: a glowing perspective grid floor receding to a razor horizon, with a handful of chunky blocks in clashing colors standing on it. The hero is one tall block caught mid-render. Its lower part is solid flat-shaded color, and its upper part is still bare wireframe, with a visible diagonal render edge between them. The feeling is a computer showing off that it can do depth: giddy, brash, electric. "Crazy" and "wild" mean an overconfident excess of color and edge, not messy clutter.

# Invented specifics
- Eye level sits at the horizon, so tall blocks have no top face visible and low blocks show their tops.
- Hero block: tall slab, hot pink front face, violet side face, upper two-thirds drawn only as white 4px wire edges, with all twelve edges visible. Hidden lines are NOT removed, which is the authentic early-CG tell.
- A dashed white diagonal line marks the render edge on the hero block, as if a scan were still sweeping.
- Left foreground: big cube, cyan front, yellow top, magenta side.
- Centre mid-ground: small see-through lime wireframe cube.
- Right foreground: low yellow block with lime top and orange side.
- Two tiny distant blocks (lime/orange) sitting on the horizon for scale.
- Grid: cyan lines, about 28 radial lines to one vanishing point and horizontal lines bunched toward the horizon, which creates a shimmer where they get too dense.
- Sky: near-black fading to deep purple, with 8 flat magenta stripes that thicken toward the horizon. No sun, no stars, no mountains.
- No text, no HUD, no logos.

# Composition
Square frame. Horizon at about 42% from the top, with a white 3px horizon line. The vanishing point is centre. Focal point: the hero block's half-wire, half-fill transition, placed right of centre on a third line. The large left cube balances it with weight, and the small wire cube sits between them. Foreground blocks are cropped by the bottom or left edge to push depth. Palette: void black #05000F, deep purple #3A0A6E, grid cyan #00E5FF, hot pink #FF2E93, acid yellow #FFE600, lime #7CFF00, orange #FF6A00, violet #6A00FF, wire white #FFFFFF. Lighting: none, so all faces are flat fills with no gradients, and each face is a different pure color to fake lighting. Depth comes only from perspective convergence, scale, and the thinning of grid spacing. A faint neon bloom on the cyan lines is acceptable.

# Craft notes
- Flat polygon fills with a thin black outline (about 3px at 1024) on solid blocks, like a vector plotter or early framebuffer.
- Wire edges are uniform weight with no anti-aliased glow, and corners stay crisp.
- Perspective must be a correct one-point construction so the blocks look mathematically placed, not hand-drawn.
- Keep the shapes few and big, with seven or fewer blocks. The wire/fill split must read in one glance.
- Use mild banding or a faint scanline texture only if it stays subtle.

# Avoid
- The chrome-and-sunset synthwave cliche: a striped setting sun, palm trees, mountains, a pink/blue gradient sky.
- Smooth modern 3D with soft shadows, reflections, glossy materials, or ray-traced realism.
- A symmetrical, tidy "grid with a few cubes" with every block fully filled and equal in treatment. It needs the half-rendered moment.
