import type { DogStateUpdate } from '../electron/preload';
import './style.css';

declare global {
  interface Window {
    dogApi: {
      onState(callback: (update: DogStateUpdate) => void): () => void;
      sendEvent(event: 'click' | 'double-click' | 'hover' | 'feed' | 'sleep' | 'wake'): void;
      dragStart(screenX: number, screenY: number): void;
      dragMove(screenX: number, screenY: number): void;
      dragEnd(): void;
    };
  }
}

const root = document.querySelector<HTMLElement>('#pet-root');
const pet = document.querySelector<HTMLButtonElement>('#pet');
const bubble = document.querySelector<HTMLElement>('#bubble');
const image = document.querySelector<HTMLImageElement>('#dog-image');

let bubbleTimer: number | undefined;
let hoverTimer: number | undefined;
let dragging = false;
let animationTimer: number | undefined;
let animationFrames: string[] = ['/dog/dev-dog.svg'];
let animationIndex = 0;

function assetUrl(path: string) {
  const cleanPath = path.replace(/^\//, '');
  return window.location.protocol === 'file:' ? cleanPath : `/${cleanPath}`;
}

const fallbackFrames: Record<DogStateUpdate['state'], string[]> = {
  idle: ['/dog/idle/idle-0001.webp'],
  walk: ['/dog/walk/walk-0001.webp'],
  happy: ['/dog/happy/happy-0001.webp'],
  pet: ['/dog/pet/pet-0001.webp'],
  sleep: ['/dog/sleep/sleep-0001.webp'],
  drag: ['/dog/idle/idle-0001.webp'],
  attention: ['/dog/attention/attention-0001.webp'],
  blink: ['/dog/idle/idle-0001.webp'],
};

const frameDelay: Record<DogStateUpdate['state'], number> = {
  idle: 1000,
  walk: 120,
  happy: 240,
  pet: 420,
  sleep: 180,
  drag: 420,
  attention: 320,
  blink: 105,
};

async function loadManifest() {
  try {
    const response = await fetch(assetUrl('dog/manifest.json'));
    if (!response.ok) return;
    const manifest = await response.json() as Partial<Record<DogStateUpdate['state'], string[]>>;
    Object.assign(fallbackFrames, manifest);
  } catch {
    // The development silhouette remains available when processed assets are absent.
  }
}

function playFrames(state: DogStateUpdate['state']) {
  window.clearInterval(animationTimer);
  animationFrames = fallbackFrames[state] ?? ['/dog/dev-dog.svg'];
  animationIndex = 0;
  if (image) image.src = assetUrl(animationFrames[0]);
  if (animationFrames.length < 2) return;
  const loopAnimation = state !== 'blink';
  animationTimer = window.setInterval(() => {
    if (animationIndex >= animationFrames.length - 1) {
      if (!loopAnimation) {
        window.clearInterval(animationTimer);
        return;
      }
      animationIndex = 0;
    } else {
      animationIndex += 1;
    }
    if (image) image.src = assetUrl(animationFrames[animationIndex]);
  }, frameDelay[state]);
}

function showBubble(text: string, duration = 1800) {
  if (!bubble) return;
  bubble.textContent = text;
  bubble.classList.add('visible');
  window.clearTimeout(bubbleTimer);
  bubbleTimer = window.setTimeout(() => bubble.classList.remove('visible'), duration);
}

function applyState(update: DogStateUpdate) {
  root?.classList.remove('state-idle', 'state-walk', 'state-happy', 'state-pet', 'state-sleep', 'state-drag', 'state-attention', 'state-blink');
  root?.classList.add(`state-${update.state}`);
  root?.style.setProperty('--direction', String(update.direction));
  playFrames(update.state);
  showBubble(update.message, update.state === 'idle' ? 1000 : 1800);
}

void loadManifest();
window.dogApi.onState(applyState);

pet?.addEventListener('click', () => window.dogApi.sendEvent('click'));
pet?.addEventListener('dblclick', () => window.dogApi.sendEvent('double-click'));
pet?.addEventListener('mouseenter', () => {
  window.clearTimeout(hoverTimer);
  hoverTimer = window.setTimeout(() => window.dogApi.sendEvent('hover'), 350);
});
pet?.addEventListener('mouseleave', () => window.clearTimeout(hoverTimer));

pet?.addEventListener('pointerdown', (event) => {
  if (event.button !== 0) return;
  dragging = true;
  pet.setPointerCapture(event.pointerId);
  window.dogApi.dragStart(event.screenX, event.screenY);
});
pet?.addEventListener('pointermove', (event) => {
  if (!dragging) return;
  window.dogApi.dragMove(event.screenX, event.screenY);
});
pet?.addEventListener('pointerup', (event) => {
  if (!dragging) return;
  dragging = false;
  pet.releasePointerCapture(event.pointerId);
  window.dogApi.dragEnd();
});

document.addEventListener('keydown', (event) => {
  if (event.key === 'Enter') window.dogApi.sendEvent('click');
  if (event.key === ' ') window.dogApi.sendEvent('feed');
});
