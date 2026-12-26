import { app, BrowserWindow, Menu, nativeImage, screen, Tray } from 'electron';
import { ipcMain } from 'electron';
import { join } from 'node:path';

type DogState = 'idle' | 'walk' | 'happy' | 'pet' | 'sleep' | 'drag' | 'attention' | 'blink';
type DogEvent = 'click' | 'double-click' | 'hover' | 'feed' | 'sleep' | 'wake';

let mainWindow: BrowserWindow | null = null;
let tray: Tray | null = null;
let state: DogState = 'idle';
let direction: 1 | -1 = -1;
let stateUntil = Date.now() + 2400;
let dragOffset = { x: 0, y: 0 };
let dragging = false;
let tickTimer: NodeJS.Timeout | null = null;

const messages: Record<DogState, string> = {
  idle: '我在这里陪你。',
  walk: '去桌面上巡逻一下。',
  happy: '摸到我啦。',
  pet: '舒服，再摸一下。',
  sleep: '我先眯一会儿。',
  drag: '带我去哪里？',
  attention: '你在看我吗？',
  blink: '看我一下。',
};

function displayForWindow() {
  const point = mainWindow?.getPosition() ?? [0, 0];
  return screen.getDisplayNearestPoint({ x: point[0], y: point[1] });
}

function publishState() {
  if (!mainWindow || mainWindow.isDestroyed()) return;
  mainWindow.webContents.send('dog:state', {
    state,
    direction,
    message: messages[state],
  });
}

function setState(next: DogState, durationMs = 2200) {
  state = next;
  stateUntil = Date.now() + durationMs;
  publishState();
}

function moveWithBounds() {
  if (!mainWindow || mainWindow.isDestroyed() || dragging || state !== 'walk') return;
  const [x, y] = mainWindow.getPosition();
  const [width, height] = mainWindow.getSize();
  const workArea = displayForWindow().workArea;
  const left = workArea.x + 8;
  const right = workArea.x + workArea.width - width - 8;
  const nextX = x + direction * 3;
  if (nextX <= left || nextX >= right) {
    direction = direction === 1 ? -1 : 1;
    setState('idle', 1500);
    return;
  }
  const floor = workArea.y + workArea.height - height - 8;
  mainWindow.setPosition(nextX, Math.min(y, floor));
}

function tick() {
  moveWithBounds();
  if (dragging || state === 'sleep') return;
  if (Date.now() < stateUntil) return;
  if (state === 'happy' || state === 'pet' || state === 'attention') {
    setState('idle', 2800);
    return;
  }
  if (state === 'blink') {
    setState('idle', 2200);
    return;
  }
  if (state === 'walk') {
    setState('idle', 2200);
    return;
  }
  if (state === 'idle') {
    const roll = Math.random();
    if (roll < 0.02) {
      setState('walk', 6000 + Math.round(Math.random() * 4000));
    } else if (roll < 0.14) {
      setState('blink', 1900);
    } else {
      stateUntil = Date.now() + 2000 + Math.round(Math.random() * 3500);
    }
  }
}

function handleDogEvent(event: DogEvent) {
  if (event === 'click') setState('happy', 1200);
  if (event === 'double-click') setState('pet', 1800);
  if (event === 'hover' && state === 'idle') setState('attention', 900);
  if (event === 'feed') setState('happy', 2600);
  if (event === 'sleep') setState('sleep', 60_000);
  if (event === 'wake') setState('idle', 1200);
}

function createTray() {
  if (!mainWindow) return;
  const trayPath = join(app.getAppPath(), 'assets', 'tray.png');
  const icon = nativeImage.createFromPath(trayPath);
  tray = new Tray(icon.isEmpty() ? nativeImage.createEmpty() : icon);
  tray.setToolTip('Dog Desktop Pet');
  tray.setContextMenu(Menu.buildFromTemplate([
    { label: '显示狗狗', click: () => mainWindow?.show() },
    { label: '让狗狗休息', click: () => handleDogEvent('sleep') },
    { label: '叫醒狗狗', click: () => handleDogEvent('wake') },
    { type: 'separator' },
    { label: '退出', click: () => app.quit() },
  ]));
  tray.on('click', () => mainWindow?.show());
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 360,
    height: 360,
    minWidth: 240,
    minHeight: 240,
    maxWidth: 520,
    maxHeight: 520,
    frame: false,
    transparent: true,
    resizable: false,
    alwaysOnTop: true,
    skipTaskbar: true,
    backgroundColor: '#00000000',
    webPreferences: {
      preload: join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
    },
  });
  mainWindow.setAlwaysOnTop(true, 'floating');

  const display = screen.getPrimaryDisplay().workArea;
  mainWindow.setPosition(display.x + display.width - 390, display.y + display.height - 390);

  const isDevelopment = process.argv.includes('--dev');
  if (!isDevelopment) {
    void mainWindow.loadFile(join(__dirname, '..', 'dist', 'index.html'));
  } else {
    void mainWindow.loadURL('http://127.0.0.1:5173');
    mainWindow.webContents.openDevTools({ mode: 'detach' });
  }
  mainWindow.webContents.on('did-finish-load', publishState);

  mainWindow.webContents.on('context-menu', () => {
    const menu = Menu.buildFromTemplate([
      { label: '喂它一下', click: () => handleDogEvent('feed') },
      { label: '休息', click: () => handleDogEvent('sleep') },
      { label: '叫醒', click: () => handleDogEvent('wake') },
      { type: 'separator' },
      { label: '隐藏', click: () => mainWindow?.hide() },
      { label: '退出', click: () => app.quit() },
    ]);
    menu.popup({ window: mainWindow ?? undefined });
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
  createTray();
  publishState();
  tickTimer = setInterval(tick, 120);
}

ipcMain.on('dog:event', (_event, dogEvent: DogEvent) => handleDogEvent(dogEvent));
ipcMain.on('dog:drag-start', (_event, point: { screenX: number; screenY: number }) => {
  if (!mainWindow) return;
  const [x, y] = mainWindow.getPosition();
  dragOffset = { x: point.screenX - x, y: point.screenY - y };
  dragging = true;
  setState('drag', 60_000);
});
ipcMain.on('dog:drag-move', (_event, point: { screenX: number; screenY: number }) => {
  if (!mainWindow || !dragging) return;
  mainWindow.setPosition(point.screenX - dragOffset.x, point.screenY - dragOffset.y);
});
ipcMain.on('dog:drag-end', () => {
  dragging = false;
  setState('idle', 2000);
});

app.whenReady().then(createWindow);
app.on('window-all-closed', () => {
  // Keep the tray process alive until the user chooses Exit.
});
app.on('before-quit', () => {
  if (tickTimer) clearInterval(tickTimer);
  tray?.destroy();
});
