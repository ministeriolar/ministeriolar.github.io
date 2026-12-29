// LAR Diário: login com Google e progresso salvo na nuvem (Firebase).
// O app chama start() só quando existe um firebaseConfig no index.html.
// Quem não entra continua usando o app normalmente, com o progresso salvo só no aparelho.
import { initializeApp } from './firebase/firebase-app.js';
import { getAuth, GoogleAuthProvider, onAuthStateChanged, signInWithPopup, signInWithRedirect, getRedirectResult, signOut } from './firebase/firebase-auth.js';
import { initializeFirestore, persistentLocalCache, persistentMultipleTabManager, doc, getDocFromServer, setDoc, onSnapshot, deleteField, serverTimestamp } from './firebase/firebase-firestore.js';

const KEY = /^\d\d-\d\d$/;

// Mantém só dias válidos, com as 4 leituras como bits (1, 2, 4, 8).
export function clean(p) {
  const out = {};
  if (p && typeof p === 'object') for (const k in p) { const m = (p[k] | 0) & 15; if (KEY.test(k) && m) out[k] = m; }
  return out;
}

// Junta dois progressos sem perder nada: uma leitura marcada em qualquer um fica marcada.
export function union(a, b) {
  const out = clean(a), bb = clean(b);
  for (const k in bb) out[k] = (out[k] | 0) | bb[k];
  return out;
}

export function same(a, b) {
  const x = clean(a), y = clean(b), kx = Object.keys(x);
  return kx.length === Object.keys(y).length && kx.every(k => x[k] === y[k]);
}

let auth = null, db = null, ref = null, unsub = null, hooks = null;

// hooks: getP(), setP(p), user(u|null), error(e), syncedUid(), setSyncedUid(uid|null), dirty(), setDirty(bool), status(meta)
export function start(config, h) {
  hooks = h;
  const app = initializeApp(config);
  auth = getAuth(app);
  auth.languageCode = 'pt';
  db = initializeFirestore(app, { localCache: persistentLocalCache({ tabManager: persistentMultipleTabManager() }) });
  getRedirectResult(auth).catch(e => hooks.error(e));
  onAuthStateChanged(auth, u => { connect(u).catch(e => hooks.error(e)); });
}

async function connect(u) {
  if (unsub) { unsub(); unsub = null; }
  ref = null;
  hooks.user(u);
  if (!u) return;
  const myRef = doc(db, 'users', u.uid);
  ref = myRef;
  // Na primeira vez neste aparelho (ou com mudanças que não chegaram na nuvem), junta o progresso local com o da conta.
  const trusted = hooks.syncedUid() === u.uid && !hooks.dirty();
  if (!trusted) {
    let remote = null;
    try { const s = await getDocFromServer(myRef); remote = s.exists() ? clean(s.data().p) : {}; } catch (e) { remote = null; }
    if (ref !== myRef) return;
    const local = hooks.getP();
    if (remote) {
      const merged = union(remote, local);
      // merge: true só acrescenta dias; nunca apaga o que outro aparelho salvou.
      if (!same(merged, remote)) { hooks.setDirty(true); setDoc(myRef, { p: merged, t: serverTimestamp() }, { merge: true }).catch(e => hooks.error(e)); }
      hooks.setP(merged);
    } else if (Object.keys(clean(local)).length) {
      // Sem internet agora: manda o que tem no aparelho, e a nuvem junta quando a conexão voltar.
      hooks.setDirty(true);
      setDoc(myRef, { p: clean(local), t: serverTimestamp() }, { merge: true }).catch(e => hooks.error(e));
    }
    hooks.setSyncedUid(u.uid);
  }
  unsub = onSnapshot(myRef, { includeMetadataChanges: true }, s => {
    if (ref !== myRef) return;
    if (s.exists()) hooks.setP(clean(s.data().p));
    if (!s.metadata.hasPendingWrites && !s.metadata.fromCache) hooks.setDirty(false);
    hooks.status(s.metadata);
  }, e => hooks.error(e));
}

// Salva um dia (k) ou, sem k, o progresso inteiro (usado por "zerar", "marcar todos" e importar).
export function push(p, k) {
  if (!ref) return false;
  hooks.setDirty(true);
  let w;
  if (k) { const m = (p[k] | 0) & 15; w = setDoc(ref, { p: { [k]: m || deleteField() }, t: serverTimestamp() }, { merge: true }); }
  else w = setDoc(ref, { p: clean(p), t: serverTimestamp() });
  w.catch(e => hooks.error(e));
  return true;
}

export async function login() {
  const prov = new GoogleAuthProvider();
  prov.setCustomParameters({ prompt: 'select_account' });
  try { await signInWithPopup(auth, prov); }
  catch (e) {
    // Onde a janela de login não abre, entra pela página inteira.
    if (e && (e.code === 'auth/popup-blocked' || e.code === 'auth/operation-not-supported-in-this-environment')) return signInWithRedirect(auth, prov);
    throw e;
  }
}

export function logout() { return signOut(auth); }
