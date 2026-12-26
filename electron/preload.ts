import { contextBridge, ipcRenderer } from 'electron';

export type DogState = 'idle' | 'walk' | 'happy' | 'pet' | 'sleep' | 'drag' | 'attention' | 'blink';

export interface DogStateUpdate {
  state: DogState;
  direction: 1 | -1;
  message: string;
}

contextBridge.exposeInMainWorld('dogApi', {
  onState(callback: (update: DogStateUpdate) => void) {
    const listener = (_event: Electron.IpcRendererEvent, update: DogStateUpdate) => callback(update);
    ipcRenderer.on('dog:state', listener);
    return () => ipcRenderer.removeListener('dog:state', listener);
  },
  sendEvent(event: 'click' | 'double-click' | 'hover' | 'feed' | 'sleep' | 'wake') {
    ipcRenderer.send('dog:event', event);
  },
  dragStart(screenX: number, screenY: number) {
    ipcRenderer.send('dog:drag-start', { screenX, screenY });
  },
  dragMove(screenX: number, screenY: number) {
    ipcRenderer.send('dog:drag-move', { screenX, screenY });
  },
  dragEnd() {
    ipcRenderer.send('dog:drag-end');
  },
});
