import { buildScene } from './scene.js';
import { animate } from './behavior.js';

const FOLDER_TITLE = 'New Tab';
const MAX_SHORTCUTS = 20;
const CELL_PX = 14;
const MODE_KEY = 'cozy-claude-mode';
const MODES = ['auto', 'light', 'dark'];
const MODE_LABEL = { auto: 'auto', light: 'light', dark: 'dark' };

const root = document.documentElement;
const darkQuery = matchMedia('(prefers-color-scheme: dark)');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
const IDLE_MS = 2 * 60 * 1000;
const ACTIVITY_THROTTLE_MS = 1000;

// --- Light and dark mode ---------------------------------------------------

const storedMode = () => {
  const value = localStorage.getItem(MODE_KEY);
  return MODES.includes(value) ? value : 'auto';
};

const effectiveMode = (mode) => {
  if (mode !== 'auto') return mode;
  return darkQuery.matches ? 'dark' : 'light';
};

// --- Scene: awake at the desk in dark mode, asleep in light mode --------------
// In dark mode the mascot also falls asleep after IDLE_MS without input and
// wakes up with a jump on the next mouse or keyboard event.

let currentScene = null;
let stopBehavior = () => {};
let idle = false;
let idleTimer = 0;
let lastActivity = 0;

const showScene = (name, { greet = false } = {}) => {
  if (currentScene === name) return;
  stopBehavior();
  const scene = buildScene(name, CELL_PX);
  document.getElementById('scene').replaceChildren(scene.svg);
  stopBehavior = animate(scene, { motion: !reducedMotion.matches, greet });
  currentScene = name;
};

const wantedScene = () => (root.dataset.mode === 'dark' && !idle ? 'awake' : 'asleep');

const armIdleTimer = () => {
  clearTimeout(idleTimer);
  idleTimer = setTimeout(() => {
    idle = true;
    showScene(wantedScene());
  }, IDLE_MS);
};

const onActivity = () => {
  const now = Date.now();
  if (!idle && now - lastActivity < ACTIVITY_THROTTLE_MS) return;
  lastActivity = now;
  const wasIdle = idle;
  idle = false;
  armIdleTimer();
  if (wasIdle) showScene(wantedScene(), { greet: true });
};

const applyMode = () => {
  const mode = storedMode();
  root.dataset.mode = effectiveMode(mode);
  document.getElementById('mode-toggle').textContent = MODE_LABEL[mode];
  showScene(wantedScene());
};

const cycleMode = () => {
  const next = MODES[(MODES.indexOf(storedMode()) + 1) % MODES.length];
  localStorage.setItem(MODE_KEY, next);
  applyMode();
};

// --- Shortcuts from a bookmarks folder --------------------------------------

const faviconUrl = (pageUrl) => {
  const url = new URL(chrome.runtime.getURL('/_favicon/'));
  url.searchParams.set('pageUrl', pageUrl);
  url.searchParams.set('size', '32');
  return url.toString();
};

const findFolder = async () => {
  const matches = await chrome.bookmarks.search({ title: FOLDER_TITLE });
  return matches.find((node) => !node.url) ?? null;
};

const shortcutTile = ({ title, url }) => {
  const link = document.createElement('a');
  link.className = 'shortcut';
  link.href = url;

  const icon = document.createElement('img');
  icon.className = 'shortcut-icon';
  icon.src = faviconUrl(url);
  icon.alt = '';
  icon.width = 24;
  icon.height = 24;

  const label = document.createElement('span');
  label.className = 'shortcut-label';
  label.textContent = title || new URL(url).hostname;

  const badge = document.createElement('span');
  badge.className = 'shortcut-badge';
  badge.append(icon);

  link.append(badge, label);
  return link;
};

const renderShortcuts = async () => {
  const list = document.getElementById('shortcuts');
  const hint = document.getElementById('shortcuts-hint');
  try {
    const folder = await findFolder();
    const children = folder ? await chrome.bookmarks.getChildren(folder.id) : [];
    const links = children.filter((node) => node.url).slice(0, MAX_SHORTCUTS);
    list.replaceChildren(...links.map(shortcutTile));
    hint.hidden = links.length > 0;
  } catch (error) {
    console.error('Could not read the bookmarks folder:', error);
    list.replaceChildren();
    hint.hidden = false;
  }
};

// --- Start --------------------------------------------------------------------

document.getElementById('mode-toggle').addEventListener('click', cycleMode);
darkQuery.addEventListener('change', applyMode);
reducedMotion.addEventListener('change', () => {
  currentScene = null; // rebuild with or without motion
  applyMode();
});
for (const event of ['pointermove', 'pointerdown', 'keydown', 'wheel']) {
  window.addEventListener(event, onActivity, { passive: true });
}
applyMode();
armIdleTimer();

renderShortcuts();
for (const event of ['onCreated', 'onRemoved', 'onChanged', 'onMoved', 'onChildrenReordered']) {
  chrome.bookmarks[event].addListener(renderShortcuts);
}
