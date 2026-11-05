// Brings a scene from scene.js to life: the mascot blinks, looks around,
// types, jumps and waves; a white cat now and then walks in from the left,
// sits next to the mascot, sometimes naps, and walks away again.
//
// animate() returns a stop function. Rebuilding the scene must call it first,
// so no timer keeps drawing into a scene that is gone.

const random = (min, max) => min + Math.random() * (max - min);
const pick = (list) => list[Math.floor(Math.random() * list.length)];
const chance = (probability) => Math.random() < probability;

const SECOND = 1000;
const STEP_MS = 160; // one cell of cat walking

export const animate = (scene, { motion = true, greet = false } = {}) => {
  const controller = new AbortController();
  const { signal } = controller;
  if (!motion) return () => controller.abort();

  // Resolves after ms, or at once when the scene stops.
  const wait = (ms) =>
    new Promise((resolve) => {
      const id = setTimeout(resolve, ms);
      signal.addEventListener('abort', () => {
        clearTimeout(id);
        resolve();
      }, { once: true });
    });

  // Shows frames one after another: [frame, ms, lift?].
  const play = async (actor, steps) => {
    for (const [frame, ms, lift = 0] of steps) {
      if (signal.aborted) return;
      scene.setFrame(actor, frame, { lift });
      await wait(ms);
    }
  };

  const awake = scene.name === 'awake';
  const restFrame = awake ? 'awake' : 'asleep';
  let mascotBusy = false;

  // Runs one mascot action unless another one is playing.
  const act = async (action) => {
    if (mascotBusy || signal.aborted) return;
    mascotBusy = true;
    await action();
    if (!signal.aborted) scene.setFrame('mascot', restFrame);
    mascotBusy = false;
  };

  // --- Mascot actions ---------------------------------------------------------

  const lookAround = () =>
    play('mascot', [
      ['lookLeft', 900],
      ['awake', 300],
      ['lookRight', 900],
      ['awake', 200],
    ]);

  const typeOnLaptop = async () => {
    const screens = ['text1', 'text2', 'text3'];
    for (let i = 0; i < 15 && !signal.aborted; i += 1) {
      scene.setFrame('mascot', i % 2 ? 'typeRight' : 'typeLeft');
      scene.setFrame('laptop', screens[Math.min(Math.floor(i / 4), screens.length - 1)]);
      await wait(170);
    }
    await play('mascot', [['awake', 900]]);
    if (!signal.aborted) scene.setFrame('laptop', 'open');
  };

  const jump = () =>
    play('mascot', [
      ['awake', 90, 1],
      ['awake', 160, 2],
      ['awake', 90, 1],
      ['awake', 120, 0],
    ]);

  const wave = () =>
    play('mascot', [
      ['waveMid', 180],
      ['waveUp', 260],
      ['waveMid', 220],
      ['waveUp', 260],
      ['waveMid', 180],
    ]);

  // Asleep: opens the eyes, glances around, falls asleep again.
  const stir = () =>
    play('mascot', [
      ['awake', 700],
      ['lookLeft', 500],
      ['lookRight', 500],
      ['blink', 160],
      ['awake', 300],
    ]);

  // --- Mascot loops -----------------------------------------------------------

  const blinkLoop = async () => {
    while (!signal.aborted) {
      await wait(random(2.5 * SECOND, 6 * SECOND));
      if (!mascotBusy && scene.frameOf('mascot') === 'awake') {
        await act(() => play('mascot', [['blink', 140]]));
      }
    }
  };

  const actionLoop = async () => {
    while (!signal.aborted) {
      await wait(random(10 * SECOND, 25 * SECOND));
      await act(pick([lookAround, typeOnLaptop, jump, wave]));
    }
  };

  const breatheLoop = async () => {
    let breathIn = false;
    while (!signal.aborted) {
      await wait(1.4 * SECOND);
      if (mascotBusy) continue;
      breathIn = !breathIn;
      scene.setFrame('mascot', breathIn ? 'asleepBreath' : 'asleep');
    }
  };

  // --- Cat --------------------------------------------------------------------

  const walk = async (from, to, facing) => {
    const suffix = facing === 'left' ? 'Left' : '';
    const step = Math.sign(to - from);
    if (step === 0) return;
    for (let x = from, i = 0; x !== to + step && !signal.aborted; x += step, i += 1) {
      scene.setFrame('cat', `${i % 2 ? 'walkB' : 'walkA'}${suffix}`, { x });
      await wait(STEP_MS);
    }
  };

  const sitFor = async (ms) => {
    const until = Date.now() + ms;
    while (Date.now() < until && !signal.aborted) {
      scene.setFrame('cat', 'sit');
      await wait(random(0.8 * SECOND, 1.6 * SECOND));
      const fidget = pick(['sitTail', 'sitBlink', 'sit']);
      scene.setFrame('cat', fidget);
      await wait(fidget === 'sitBlink' ? 150 : 350);
    }
  };

  const napFor = async (ms) => {
    const until = Date.now() + ms;
    let breathIn = false;
    while (Date.now() < until && !signal.aborted) {
      breathIn = !breathIn;
      scene.setFrame('cat', breathIn ? 'sleepBreath' : 'sleep');
      await wait(1.7 * SECOND);
    }
  };

  const catVisit = async () => {
    const { catSpot, catOffstage } = scene;
    await walk(catOffstage, catSpot, 'right');
    await sitFor(random(4 * SECOND, 8 * SECOND));
    // Next to a sleeping mascot the cat is more likely to stay for a nap.
    if (chance(awake ? 0.35 : 0.7)) {
      await napFor(random(60 * SECOND, 180 * SECOND));
      await sitFor(2 * SECOND);
    }
    if (signal.aborted) return;
    scene.setFrame('cat', 'sitLeft');
    await wait(400);
    await walk(catSpot, catOffstage, 'left');
    if (!signal.aborted) scene.hide('cat');
  };

  const catLoop = async () => {
    await wait(random(6 * SECOND, 15 * SECOND)); // first visit comes soon
    while (!signal.aborted) {
      await catVisit();
      await wait(random(40 * SECOND, 120 * SECOND));
    }
  };

  // --- Pointer ----------------------------------------------------------------

  scene.onHover('mascot', () => act(awake ? pick([jump, wave]) : stir));

  let heartShown = false;
  scene.onHover('cat', async () => {
    if (heartShown || !scene.frameOf('cat')) return;
    heartShown = true;
    scene.showLayer('heart', true);
    await wait(1.4 * SECOND);
    scene.showLayer('heart', false);
    heartShown = false;
  });

  // --- Start --------------------------------------------------------------------

  if (awake) {
    if (greet) act(jump);
    blinkLoop();
    actionLoop();
  } else {
    breatheLoop();
  }
  catLoop();

  return () => controller.abort();
};
