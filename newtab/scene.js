// Pixel-art scene for the new tab page, drawn as SVG rectangles on a grid.
//
// Every frame is a list of strings, one character per grid cell. Frames stand
// on a shared ground line: the last string of a frame is the bottom row.
// One SVG user unit is one cell, so moving by 1 moves by exactly one cell.
//
// Cell characters map to CSS classes, so colors come from the page's CSS
// variables and follow the light or dark mode:
//   O accent, G gray, S screen, W mug, K ink, Z sleep letters, C cat,
//   L cat outline, H heart, . empty.

const CELL_CLASS = {
  O: 'c-accent',
  G: 'c-gray',
  S: 'c-screen',
  W: 'c-mug',
  K: 'c-ink',
  Z: 'c-zzz',
  C: 'c-cat',
  L: 'c-cat-line',
  H: 'c-heart',
};

// --- Mascot ---------------------------------------------------------------
// The awake frame follows the Claude Code SVG logo: viewBox 0 0 24 24,
// one cell = 1.5 units.

const BODY_TOP = '..OOOOOOOOOOOO..';
const BODY_EYES = '..OO.OOOOOO.OO..';
const BODY_EYES_ARM_UP = '..OO.OOOOOO.OOOO';
const ARMS = 'OOOOOOOOOOOOOOOO';
const ARMS_RIGHT_UP = 'OOOOOOOOOOOOOO..';
const BODY_LOW = '..OOOOOOOOOOOO..';
const LEGS = '...O.O....O.O...';
const CLOSED_EYES = '..OKKOOOOOOKKO..';

const MASCOT = {
  awake: [BODY_TOP, BODY_TOP, BODY_EYES, BODY_EYES, ARMS, ARMS, BODY_LOW, BODY_LOW, LEGS, LEGS],
  blink: [BODY_TOP, BODY_TOP, BODY_TOP, BODY_TOP, ARMS, ARMS, BODY_LOW, BODY_LOW, LEGS, LEGS],
  lookLeft: [
    BODY_TOP, BODY_TOP, '..O.OOOOOO.OOO..', '..O.OOOOOO.OOO..',
    ARMS, ARMS, BODY_LOW, BODY_LOW, LEGS, LEGS,
  ],
  lookRight: [
    BODY_TOP, BODY_TOP, '..OOO.OOOOOO.O..', '..OOO.OOOOOO.O..',
    ARMS, ARMS, BODY_LOW, BODY_LOW, LEGS, LEGS,
  ],
  // Typing: one arm drops a row while the other stays.
  typeLeft: [
    BODY_TOP, BODY_TOP, BODY_EYES, BODY_EYES,
    '..OOOOOOOOOOOOOO', ARMS, 'OOOOOOOOOOOOOO..', BODY_LOW, LEGS, LEGS,
  ],
  typeRight: [
    BODY_TOP, BODY_TOP, BODY_EYES, BODY_EYES,
    ARMS_RIGHT_UP, ARMS, '..OOOOOOOOOOOOOO', BODY_LOW, LEGS, LEGS,
  ],
  // Waving: the right arm goes up to the eyes, then above the head.
  waveMid: [
    BODY_TOP, BODY_TOP, BODY_EYES_ARM_UP, BODY_EYES_ARM_UP,
    ARMS_RIGHT_UP, ARMS_RIGHT_UP, BODY_LOW, BODY_LOW, LEGS, LEGS,
  ],
  waveUp: [
    '..OOOOOOOOOOOOOO', '..OOOOOOOOOOOOOO', BODY_EYES, BODY_EYES,
    ARMS_RIGHT_UP, ARMS_RIGHT_UP, BODY_LOW, BODY_LOW, LEGS, LEGS,
  ],
  asleep: [BODY_TOP, BODY_TOP, BODY_TOP, CLOSED_EYES, ARMS, ARMS, BODY_LOW, BODY_LOW, LEGS, LEGS],
  // Breathing in: the body grows by one row.
  asleepBreath: [
    BODY_TOP, BODY_TOP, BODY_TOP, BODY_TOP, CLOSED_EYES,
    ARMS, ARMS, BODY_LOW, BODY_LOW, LEGS, LEGS,
  ],
};

// --- Props ------------------------------------------------------------------

const laptopFrame = (text) => [
  '.GGGGGGGGGG.',
  '.GSSSSSSSSG.',
  `.GSOSS${text}SG.`,
  '.GSSOSSSSSG.',
  '.GSOSSSSSSG.',
  '.GGGGGGGGGG.',
  'GGGGGGGGGGGG',
];

const LAPTOP = {
  open: laptopFrame('SSS'),
  text1: laptopFrame('GSS'),
  text2: laptopFrame('GGS'),
  text3: laptopFrame('GGG'),
  closed: ['.SSSSSSSSSS.', 'GGGGGGGGGGGG'],
};

const MUG = {
  mug: ['WWWWWW', 'WWWW.W', 'WWWWWW', 'WWWW..'],
};

const PLANT = {
  plant: [
    '...GG..',
    'GG.GG..',
    'GG.G.GG',
    '.G.G.GG',
    '..GGG..',
    'OOOOOOO',
    '.OOOOO.',
    '.OOOOO.',
    '..OOO..',
  ],
};

// --- Cat ------------------------------------------------------------------
// Drawn facing right, toward the mascot. Left-facing frames are mirrors.
// Every frame gets a one-cell outline, which only the light mode paints.

const CAT_FACING_RIGHT = {
  walkA: [
    '.....C..C',
    'C....CCCC',
    '.C...CCKC',
    '.CCCCCCCC',
    '..CCCCCC.',
    '..C...C..',
  ],
  walkB: [
    '.....C..C',
    'C....CCCC',
    '.C...CCKC',
    '.CCCCCCCC',
    '..CCCCCC.',
    '...C...C.',
  ],
  sit: [
    '.....C..C',
    '.....CCCC',
    '.....CCKC',
    'C...CCCC.',
    '.C.CCCCC.',
    '.CCCCCCC.',
    '..CCC.CC.',
  ],
  sitTail: [
    '.....C..C',
    '.....CCCC',
    'C....CCKC',
    '.C..CCCC.',
    '..CCCCCC.',
    '.CCCCCCC.',
    '..CCC.CC.',
  ],
  sitBlink: [
    '.....C..C',
    '.....CCCC',
    '.....CCCC',
    'C...CCCC.',
    '.C.CCCCC.',
    '.CCCCCCC.',
    '..CCC.CC.',
  ],
  sleep: [
    '.....C..C',
    '.CCC.CCCC',
    'CCCCCCKKC',
    'CCCCCCCCC',
    'GGGGGCCCC',
    'CCCCCCCC.',
  ],
  sleepBreath: [
    '.....C..C',
    '.CCCCCCCC',
    'CCCCCCKKC',
    'CCCCCCCCC',
    'GGGGGCCCC',
    'CCCCCCCC.',
  ],
};

// Adds the outline on the top, left and right. The bottom stays open, so the
// paws touch the ground in both modes. Small notches in the top edge, such as
// the gap between the ears, stay empty: filling them would square off the head.
const outline = (rows) => {
  const height = rows.length + 1;
  const width = rows[0].length + 2;
  const at = (x, y) => rows[y - 1]?.[x - 1] ?? '.';
  const filled = (x, y) => at(x, y) !== '.';
  // A notch is a gap of at most two cells between filled cells, with fill below.
  const inNotch = (x, y) => {
    if (filled(x, y) || !filled(x, y + 1)) return false;
    let from = x;
    let to = x;
    while (from > 0 && !filled(from - 1, y)) from -= 1;
    while (to < width && !filled(to + 1, y)) to += 1;
    return from > 0 && to < width - 1 && to - from < 2;
  };
  return Array.from({ length: height }, (_, y) =>
    Array.from({ length: width }, (_, x) => {
      if (filled(x, y)) return at(x, y);
      if (inNotch(x, y)) return '.';
      // Above a notch, only a direct side neighbour earns an outline.
      const side = filled(x - 1, y) || filled(x + 1, y) || filled(x, y - 1);
      if (inNotch(x, y + 1) && !side) return '.';
      const near = [-1, 0, 1].some((dy) => [-1, 0, 1].some((dx) => filled(x + dx, y + dy)));
      return near ? 'L' : '.';
    }).join(''),
  );
};

const mirror = (rows) => rows.map((line) => [...line].reverse().join(''));

const CAT = Object.fromEntries(
  Object.entries(CAT_FACING_RIGHT).flatMap(([name, rows]) => [
    [name, outline(rows)],
    [`${name}Left`, outline(mirror(rows))],
  ]),
);

// --- Layers -----------------------------------------------------------------

const STEAM = ['...G..', '..G...', '...G..'];

const CURSOR = [
  '............',
  '............',
  '............',
  '............',
  '......OO....',
];

const LETTER_Z = ['ZZZZ', '..Z.', '.Z..', 'ZZZZ'];

const HEART = ['.H.H.', 'HHHHH', 'HHHHH', '.HHH.', '..H..'];

export const ACTORS = {
  mascot: MASCOT,
  laptop: LAPTOP,
  mug: MUG,
  plant: PLANT,
  cat: CAT,
};

// Room on the left for the cat. It walks in from beyond this edge.
const CAT_ROOM = 13;

// Fixed actors stand in a row after the cat's room. The cat is not in the row:
// the page moves it with setFrame(..., { x }) and it starts hidden.
// Layers sit at offsets from the actor's resting top-left corner and move
// with the actor. Named layers stay hidden until showLayer() turns them on.
const SCENES = {
  awake: [
    { actor: 'mascot', frame: 'awake', interactive: true },
    { actor: 'laptop', frame: 'open', layers: [{ map: CURSOR, className: 'anim-cursor' }] },
    { actor: 'mug', frame: 'mug', layers: [{ map: STEAM, className: 'anim-steam', dy: -3 }] },
    { actor: 'plant', frame: 'plant' },
  ],
  asleep: [
    {
      actor: 'mascot',
      frame: 'asleep',
      interactive: true,
      layers: [
        { map: LETTER_Z, className: 'anim-zzz z1', dx: 17, dy: -3 },
        { map: LETTER_Z, className: 'anim-zzz z2', dx: 20, dy: -8 },
        { map: LETTER_Z, className: 'anim-zzz z3', dx: 23, dy: -13 },
      ],
    },
    { actor: 'laptop', frame: 'closed' },
    { actor: 'mug', frame: 'mug' },
  ],
};

const CAT_ITEM = {
  actor: 'cat',
  frame: 'sit',
  interactive: true,
  hidden: true,
  layers: [{ map: HEART, className: 'heart', name: 'heart', dx: 5, dy: -6 }],
};

const GAP = 1;
// Jumps and floating layers rise by up to 2 cells. Keep that much room on top.
const FLOAT_ROOM = 2;
const SVG_NS = 'http://www.w3.org/2000/svg';

const widthOf = (frames) => Math.max(...Object.values(frames).map((rows) => rows[0].length));
const tallest = (frames) => Math.max(...Object.values(frames).map((rows) => rows.length));

// Merges horizontal runs of one character into a single rectangle.
const runsOf = (map) =>
  map.flatMap((line, y) => {
    const runs = [];
    let x = 0;
    while (x < line.length) {
      const ch = line[x];
      let end = x + 1;
      while (end < line.length && line[end] === ch) end += 1;
      if (ch !== '.') runs.push({ ch, x, y, width: end - x });
      x = end;
    }
    return runs;
  });

const svgElement = (tag, attrs = {}) => {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  return node;
};

const drawMap = (parent, map, left, top) => {
  for (const { ch, x, y, width } of runsOf(map)) {
    parent.append(svgElement('rect', {
      x: left + x,
      y: top + y,
      width,
      height: 1,
      class: CELL_CLASS[ch],
    }));
  }
};

/**
 * Builds a scene and returns its <svg> plus controls for the behavior code.
 *
 * setFrame(actor, frame, { x, lift }) redraws an actor. x is the left edge in
 *   cells (defaults to where the actor stands now), lift raises it by cells.
 * hide(actor) removes an actor from view; frameOf(actor) is null while hidden.
 * xOf(actor) and widthOf(actor, frame) help move actors around.
 * catSpot is the x where the cat sits next to the mascot; catOffstage is an x
 *   where the cat is fully outside the picture.
 * showLayer(name, on) shows or hides a named layer.
 * onHover(actor, callback) runs callback when the pointer enters the actor.
 */
export const buildScene = (name, cellPx) => {
  const items = [CAT_ITEM, ...SCENES[name]];

  // Rows count up from the ground: a frame of height h starts at row -h.
  const tops = items.flatMap(({ actor, frame, layers = [] }) => {
    const restTop = -ACTORS[actor][frame].length;
    return [-tallest(ACTORS[actor]), ...layers.map(({ dy = 0 }) => restTop + dy)];
  });
  const height = -Math.min(...tops) + FLOAT_ROOM;

  let left = CAT_ROOM;
  let width = 0;
  const placed = items.map((item) => {
    const actorWidth = widthOf(ACTORS[item.actor]);
    const x = item.actor === 'cat' ? CAT_ROOM - actorWidth : left;
    const layerRights = (item.layers ?? []).map(({ map, dx = 0 }) => x + dx + map[0].length);
    width = Math.max(width, x + actorWidth, ...layerRights);
    if (item.actor !== 'cat') left += actorWidth + GAP;
    return { ...item, x };
  });

  const svg = svgElement('svg', {
    viewBox: `0 0 ${width} ${height}`,
    width: width * cellPx,
    height: height * cellPx,
    'shape-rendering': 'crispEdges',
    'aria-hidden': 'true',
  });

  const actors = new Map();
  const namedLayers = new Map();

  for (const { actor, frame, x, interactive, hidden, layers = [] } of placed) {
    // The wrapper moves the actor and its layers together.
    const wrapper = svgElement('g', { class: `actor actor-${actor}` });
    const body = svgElement('g');
    wrapper.append(body);
    svg.append(wrapper);

    const restTop = height - ACTORS[actor][frame].length;
    for (const layer of layers) {
      const layerGroup = svgElement('g', { class: layer.className });
      drawMap(layerGroup, layer.map, layer.dx ?? 0, restTop + (layer.dy ?? 0));
      wrapper.append(layerGroup);
      if (layer.name) namedLayers.set(layer.name, layerGroup);
    }

    actors.set(actor, { wrapper, body, x, lift: 0, interactive, frame: hidden ? null : frame, hover: [] });
  }

  const place = (state) => {
    state.wrapper.setAttribute('transform', `translate(${state.x} ${-state.lift})`);
  };

  const setFrame = (actor, frame, { x, lift = 0 } = {}) => {
    const state = actors.get(actor);
    const rows = ACTORS[actor][frame];
    state.frame = frame;
    state.x = x ?? state.x;
    state.lift = lift;
    state.wrapper.removeAttribute('visibility');
    state.body.replaceChildren();
    drawMap(state.body, rows, 0, height - rows.length);

    if (state.interactive) {
      // An invisible box over the frame catches the pointer.
      const hit = svgElement('rect', {
        x: 0,
        y: height - rows.length,
        width: rows[0].length,
        height: rows.length,
        class: 'hit',
      });
      hit.addEventListener('pointerenter', () => state.hover.forEach((callback) => callback()));
      state.body.append(hit);
    }
    place(state);
  };

  const hide = (actor) => {
    const state = actors.get(actor);
    state.frame = null;
    state.body.replaceChildren();
    state.wrapper.setAttribute('visibility', 'hidden');
  };

  for (const [actor, state] of actors) {
    if (state.frame) setFrame(actor, state.frame);
    else hide(actor);
  }

  const catWidth = widthOf(CAT);
  return {
    svg,
    name,
    setFrame,
    hide,
    frameOf: (actor) => actors.get(actor)?.frame ?? null,
    xOf: (actor) => actors.get(actor)?.x,
    widthOf: (actor, frame) => ACTORS[actor][frame][0].length,
    catSpot: CAT_ROOM - catWidth - 1,
    catOffstage: -catWidth,
    showLayer: (layerName, on) => namedLayers.get(layerName)?.classList.toggle('show', on),
    onHover: (actor, callback) => actors.get(actor)?.hover.push(callback),
  };
};
