import Foundation

enum NativeBridgeScript {
    static func makeScript(appName: String, appVersion: String, initialServerInfo: ServerInfo) -> String {
        let infoData = (try? JSONSerialization.data(withJSONObject: initialServerInfo.toDictionary())) ?? Data("{}".utf8)
        let infoJSON = String(data: infoData, encoding: .utf8) ?? "{}"
        let safeName = jsonString(appName)
        let safeVersion = jsonString(appVersion)

        return """
        (function () {
          if (window.agicode) return;

          const listeners = new Map();
          let dirtyDocCounter = null;
          let windowClosingHandler = null;
          let lastServerInfo = \(infoJSON);

          function invoke(method, ...args) {
            try {
              const handler = window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.agicode;
              if (!handler) return Promise.resolve(null);
              return handler.postMessage({ method: method, args: args });
            } catch (err) {
              return Promise.reject(err);
            }
          }

          function send(method, ...args) {
            invoke(method, ...args).catch(function () {});
          }

          function subscribe(eventName, cb) {
            if (typeof cb !== 'function') return function () {};
            let set = listeners.get(eventName);
            if (!set) {
              set = new Set();
              listeners.set(eventName, set);
            }
            set.add(cb);
            return function () {
              const cur = listeners.get(eventName);
              if (cur) cur.delete(cb);
            };
          }

          function decodeBase64ToBytes(b64) {
            if (!b64) return new Uint8Array(0);
            if (typeof Uint8Array.fromBase64 === 'function') {
              try { return Uint8Array.fromBase64(b64); } catch (_) {}
            }
            const binary = atob(b64);
            const len = binary.length;
            const bytes = new Uint8Array(len);
            for (let i = 0; i < len; i++) {
              bytes[i] = binary.charCodeAt(i);
            }
            return bytes;
          }

          let nativeWindowHidden = false;
          function syncHiddenAttr() {
            const root = document.documentElement;
            if (!root) return;
            if (nativeWindowHidden || document.hidden) {
              root.setAttribute('data-agicode-hidden', '1');
            } else {
              root.removeAttribute('data-agicode-hidden');
            }
          }
          document.addEventListener('visibilitychange', syncHiddenAttr, { passive: true });

          window.__agicodeDispatch = function (eventName, payload) {
            if (eventName === 'serverStatus' && payload) {
              lastServerInfo = payload;
            }
            if (eventName === 'windowHidden') {
              nativeWindowHidden = !!payload;
              syncHiddenAttr();
              return;
            }
            if (eventName === 'systemWake') {
              try { window.dispatchEvent(new Event('agicode:system-wake')); } catch (_) {}
              return;
            }
            const set = listeners.get(eventName);
            if (!set) return;
            for (const fn of Array.from(set)) {
              try {
                if (Array.isArray(payload) && (eventName === 'remoteInstallProgress' || eventName === 'remoteSshStatus' || eventName === 'browserPageChord' || eventName === 'browserCdpData')) {
                  fn.apply(null, payload);
                } else {
                  fn(payload);
                }
              } catch (e) {
                console.error('[AgiCodeBridge] listener error:', eventName, e);
              }
            }
          };

          window.__agicodeQueryClose = function () {
            let dirty = 0;
            try { dirty = dirtyDocCounter ? (dirtyDocCounter() || 0) : 0; } catch (_) {}
            if (dirty === 0) {
              try { if (windowClosingHandler) windowClosingHandler(); } catch (_) {}
            }
            return dirty;
          };

          const noop = function () {};
          const noopUnsub = function () { return noop; };
          const resolveFalse = function () { return Promise.resolve(false); };
          const resolveNull = function () { return Promise.resolve(null); };
          const resolveEmptyArray = function () { return Promise.resolve([]); };
          const resolveEmptyObj = function () { return Promise.resolve({}); };

          const agicode = {
            platform: 'darwin',
            isPackaged: true,
            app: {
              name: \(safeName),
              version: \(safeVersion),
              ppeActive: false
            },

            // Server lifecycle
            getServerInfo: function () {
              return invoke('getServerInfo').then(function (info) {
                if (info) lastServerInfo = info;
                return info || lastServerInfo;
              });
            },
            onServerStatus: function (cb) { return subscribe('serverStatus', cb); },
            restartServer: function () { return invoke('restartServer'); },
            restartServerOnPort: function (port) { return invoke('restartServerOnPort', port); },

            // Window & chrome
            isFullScreen: function () { return invoke('isFullScreen'); },
            onFullScreenChange: function (cb) { return subscribe('fullScreenChange', cb); },
            toggleFullScreen: function () { send('toggleFullScreen'); },
            setPageZoomFactor: function (factor) { send('setPageZoomFactor', factor); },
            getPageZoomFactor: function () { return invoke('getPageZoomFactor'); },
            placeTrafficLights: function (y) { return invoke('placeTrafficLights', y); },
            setOwnTrafficLights: function (own) { send('setOwnTrafficLights', !!own); },
            minimizeWindow: function () { send('minimizeWindow'); },
            closeWindow: function () { send('closeWindow'); },
            zoomWindow: function () { send('zoomWindow'); },
            setTitleBarOverlay: function (opts) { send('setTitleBarOverlay', opts || {}); },

            // Updates & render/close prefs (native macOS container defaults)
            checkForUpdates: function () {
              return Promise.resolve({ phase: 'up-to-date', currentVersion: \(safeVersion) });
            },
            ppe: resolveFalse,
            onPpeProgress: noopUnsub,
            getUpdateChannel: function () { return Promise.resolve('stable'); },
            setUpdateChannel: function () {
              return Promise.resolve({ phase: 'up-to-date', currentVersion: \(safeVersion) });
            },
            setUpdateMembership: resolveFalse,
            getRenderMode: function () {
              return Promise.resolve({ running: false, pending: false, auto: false, env: true });
            },
            setRenderMode: function () {
              return Promise.resolve({ running: false, pending: false, auto: false, env: true });
            },
            getCloseAction: function () {
              return Promise.resolve({ action: 'tray', trayAvailable: true, trayHidden: false });
            },
            setCloseAction: function () {
              return Promise.resolve({ action: 'tray', trayAvailable: true, trayHidden: false });
            },
            getTrayIcon: function () {
              return Promise.resolve({ preference: 'always', visible: true, available: true, closeToTray: true });
            },
            setTrayIcon: function () {
              return Promise.resolve({ preference: 'always', visible: true, available: true, closeToTray: true });
            },
            applyUpdate: noop,
            cancelUpdate: noop,
            verifyInstall: function () {
              return Promise.resolve({ manifest: false, dir: '', checked: 0, damaged: [] });
            },
            repairInstall: noop,
            onUpdateStatus: noopUnsub,
            openReleasesPage: noop,

            // Aux / screen windows (graceful fallback)
            openAuxWindow: resolveFalse,
            setScreenWindow: noop,
            getScreenWindows: resolveEmptyArray,
            onScreenWindows: noopUnsub,
            closeScreenWindow: resolveFalse,
            setComputerUsePreviewWindow: resolveFalse,
            onComputerUsePreviewWindowVisibility: noopUnsub,
            notifyAuxReady: noop,
            onAuxAddTab: noopUnsub,

            // Shell, dialogs & clipboard
            openExternal: function (url) { send('openExternal', url); },
            pickFolder: function (defaultPath) { return invoke('pickFolder', defaultPath || ''); },
            pickFolders: function (defaultPath) { return invoke('pickFolders', defaultPath || ''); },
            probeLocalWslDistro: resolveNull,
            relaunch: function () { send('relaunch'); },
            readClipboardFilePaths: function () { return invoke('readClipboardFilePaths'); },
            readClipboardFiles: function () {
              return invoke('readClipboardFiles').then(function (res) {
                if (!res || !Array.isArray(res.files)) return { files: [], tooLarge: [] };
                return {
                  files: res.files.map(function (item) {
                    return { name: item.name, data: decodeBase64ToBytes(item.base64) };
                  }),
                  tooLarge: Array.isArray(res.tooLarge) ? res.tooLarge : []
                };
              });
            },
            writeClipboardFiles: function (paths) { return invoke('writeClipboardFiles', paths || []); },
            editCommand: function (cmd) { return invoke('editCommand', cmd); },
            getPathForFile: function () { return ''; },

            // Menu, drop & notifications
            onMenuNavigate: function (cb) { return subscribe('menuNavigate', cb); },
            onOpenDroppedPath: function (cb) { return subscribe('openDroppedPath', cb); },
            notifyTask: function (payload) { send('notifyTask', payload || {}); },
            onNotifyClick: function (cb) { return subscribe('notifyClick', cb); },
            getNotificationSound: function () { return invoke('getNotificationSound'); },
            setNotificationSound: function (on) { send('setNotificationSound', !!on); },
            onNotificationSound: function (cb) { return subscribe('notificationSound', cb); },

            // Turn island (Electron-only overlay -> disabled cleanly)
            reportTurnIsland: noop,
            getTurnIsland: resolveNull,
            onTurnIsland: noopUnsub,
            expandTurnIsland: noop,
            openIslandTurn: noop,
            acknowledgeIslandTurns: noop,
            setTurnIslandEnabled: noop,
            getTurnIslandEnabled: resolveFalse,
            onTurnIslandEnabled: noopUnsub,
            setTurnIslandHit: noop,
            answerIslandTurn: noop,
            onIslandAnswer: noopUnsub,
            reportIslandTour: noop,
            islandTourAction: noop,
            onIslandTourEvent: noopUnsub,

            // Quit & perf telemetry
            reportUnfinishedSessions: noop,
            reportTrayUsage: noop,
            onQuitConfirm: function (cb) { return subscribe('quitConfirm', cb); },
            replyQuitConfirm: function (allow) { send('replyQuitConfirm', !!allow); },
            reportPerfSample: noop,
            reportPerfLedger: noop,

            // Files & downloads
            files: {
              downloadUrl: function (url, fileName) {
                return invoke('filesDownloadUrl', url, fileName || '');
              },
              onDownloadProgress: function (cb) { return subscribe('filesDownloadProgress', cb); },
              cancelDownload: function (id) { return invoke('filesDownloadCancel', id); },
              onDownloadDone: function (cb) { return subscribe('filesDownloadDone', cb); },
              reveal: function (path) { return invoke('filesReveal', path); },
              registerMedia: noop,
              releaseMedia: noop,
              onMediaRead: noopUnsub,
              replyMedia: noop
            },

            // Chat bridge (minimal native notification + dock badge)
            chat: {
              screenAccess: resolveFalse,
              notify: function (payload) { send('notifyTask', payload || {}); },
              setBadge: function (count) { send('setDockBadge', count); },
              announceMachine: noop,
              onLink: function (cb) { return subscribe('chatLink', cb); },
              onOpenMachine: noopUnsub,
              onMachineLink: noopUnsub,
              onFeedbackLink: noopUnsub,
              onRentalLink: noopUnsub,
              onMachineOpened: noopUnsub,
              openLink: function (url) { send('openExternal', url); },
              withdraw: noop
            },

            // Multi-window & navigation
            openHostWindow: resolveFalse,
            moveGroupToWindow: resolveFalse,
            groupWindowTargets: resolveEmptyArray,
            takeMovedGroups: resolveEmptyArray,
            takeOpenedAsNew: resolveFalse,
            onAdoptGroup: noopUnsub,
            windowIds: function () { return Promise.resolve([1]); },
            windowHostTokens: resolveEmptyObj,
            setDirtyDocCounter: function (fn) { dirtyDocCounter = fn; },
            setWindowClosingHandler: function (fn) { windowClosingHandler = fn; },
            nav: {
              onAppCommand: function (cb) { return subscribe('appCommandNav', cb); }
            },
            announceWindowEndpoint: noop,
            announceRendererMounted: function () { send('rendererMounted'); },
            announceRendererPainted: function () { send('rendererPainted'); },
            reportRendererError: function (kind, detail) { send('rendererError', kind || '', detail || ''); },

            // Electron-only optional subsystems:
            // - Keep remoteSsh / explorerMenu / loginStart / connectorSignIn / appInstall / windowShortcut / accessibility
            //   as safe stubs matching bridge-CEX5SJU9.js expectations.
            // - Intentionally omit screenshot / quickVoice / pet / browser / skylive / portForward / remoteInstall
            //   so renderer feature-detection hides unavailable Electron-only chrome cleanly.
            windowShortcut: { get: resolveNull, set: resolveFalse },
            explorerMenu: { get: resolveFalse, set: resolveFalse, onOpenFolder: noopUnsub, takePending: resolveNull },
            loginStart: { get: resolveFalse, set: resolveFalse },
            accessibility: { get: resolveFalse, setLimited: resolveFalse },
            connectorSignIn: {
              appLink: true,
              take: resolveNull,
              onArrived: noopUnsub,
              listen: resolveFalse,
              stop: resolveFalse
            },
            appInstall: {
              install: resolveFalse,
              uninstall: resolveFalse,
              list: resolveEmptyArray,
              onChanged: noopUnsub,
              openWindow: resolveFalse,
              reveal: resolveFalse,
              intent: noop,
              onIntent: noopUnsub,
              takeIntents: resolveEmptyArray
            },
            remoteSsh: {
              list: resolveEmptyArray,
              add: function () { return Promise.reject(new Error('Remote SSH is unavailable in the native macOS shell')); },
              probeTarget: function () { return Promise.reject(new Error('Remote SSH is unavailable in the native macOS shell')); },
              remove: function () { return Promise.resolve(); },
              rename: function () { return Promise.reject(new Error('Remote SSH is unavailable in the native macOS shell')); },
              connect: function () { return Promise.reject(new Error('Remote SSH is unavailable in the native macOS shell')); },
              disconnect: function () { return Promise.resolve(); },
              retryNow: function () { return Promise.resolve(); },
              stopRemote: function () { return Promise.resolve(); },
              uninstall: function () { return Promise.resolve(); },
              onStatus: noopUnsub,
              onAskpass: noopUnsub,
              answerAskpass: noop,
              hasPublicKey: resolveFalse,
              sshConfigHosts: resolveEmptyArray,
              sshPrivateKeys: resolveEmptyArray,
              pushableAuthToken: resolveNull,
              pushableRelayMode: resolveNull,
              delegatedAuthPair: resolveNull,
              onLocalAuthChange: noopUnsub,
              log: noop
            }
          };

          Object.defineProperty(window, 'agicode', {
            value: agicode,
            writable: false,
            configurable: false
          });

          // Emulate Electron's -webkit-app-region: drag for macOS frameless window drag & double-click zoom.
          const interactiveSelector = 'button, a, input, textarea, select, [role="button"], [role="tab"], [contenteditable="true"], .no-drag';
          document.addEventListener('mousedown', function (ev) {
            if (ev.button !== 0 || ev.defaultPrevented) return;
            const target = ev.target instanceof Element ? ev.target : null;
            if (!target) return;
            if (document.documentElement.hasAttribute('data-floating-open') || document.documentElement.hasAttribute('data-scrim-open')) return;
            if (target.closest(interactiveSelector)) return;
            if (!target.closest('.drag-region')) return;
            if (ev.detail === 2) {
              send('zoomWindow');
            } else {
              send('startWindowDrag');
            }
          }, false);
        })();
        """
    }

    private static func jsonString(_ value: String) -> String {
        guard let data = try? JSONSerialization.data(withJSONObject: [value]),
              let raw = String(data: data, encoding: .utf8),
              raw.count >= 2 else {
            return "\"AgiCode\""
        }
        return String(raw.dropFirst().dropLast())
    }
}
