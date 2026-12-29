// LAR Diário: login com Google e progresso salvo na nuvem (Firebase).
// O app só carrega este arquivo para quem já entrou antes ou toca em "Entrar com Google".
// Quem não entra continua usando o app normalmente, com o progresso salvo só no aparelho.
import { initializeApp } from './firebase/firebase-app.js';
import { getAuth, GoogleAuthProvider, onAuthStateChanged, signInWithPopup, signInWithRedirect, getRedirectResult, signOut } from './firebase/firebase-auth.js';

const KEY = /^\d\d-\d\d$/;
export const LAUNCH = 2026; // ano em que o app saiu; progresso antigo, sem ano, é deste ano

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

// Estado completo: y = ano do plano em andamento, p = progresso desse ano, a = anos anteriores guardados.
export function cleanState(d) {
  d = d && typeof d === 'object' ? d : {};
  const y = Number.isInteger(d.y) && d.y >= 2000 && d.y < 2200 ? d.y : LAUNCH, a = {};
  if (d.a && typeof d.a === 'object') for (const k in d.a) if (/^\d{4}$/.test(k) && +k < y) { const m = clean(d.a[k]); if (Object.keys(m).length) a[k] = m; }
  return { y, p: clean(d.p), a };
}

export function mergeStates(A, B) {
  A = cleanState(A); B = cleanState(B);
  // O ano em andamento vem de quem tem leituras marcadas; um aparelho novo, vazio, não empurra o ano.
  const has = S => Object.keys(S.p).length > 0;
  // Um ano já guardado (arquivado) nunca volta a ser o ano em andamento.
  const yp = has(A) || has(B) ? Math.max(...[A, B].filter(has).map(S => S.y)) : Math.max(A.y, B.y);
  const ya = Math.max(0, ...[A, B].flatMap(S => Object.keys(S.a).map(Number)));
  const y = Math.max(yp, ya + 1 > 1 ? ya + 1 : 0), a = {};
  let p = {};
  for (const S of [A, B]) {
    for (const k in S.a) a[k] = union(a[k], S.a[k]);
    if (S.y < y) { if (has(S)) a[S.y] = union(a[S.y], S.p); }
    else if (S.y === y) p = union(p, S.p);
  }
  return { y, p, a };
}

export function sameState(A, B) {
  A = cleanState(A); B = cleanState(B);
  if (A.y !== B.y || !same(A.p, B.p)) return false;
  const ka = Object.keys(A.a), kb = Object.keys(B.a);
  return ka.length === kb.length && ka.every(k => same(A.a[k], B.a[k]));
}

let auth = null, fs = null, db = null, ref = null, unsub = null, hooks = null, app = null;

// O banco (a parte mais pesada) só é baixado depois que a pessoa entra.
async function store() {
  if (!fs) {
    const m = await import('./firebase/firebase-firestore.js');
    db = m.initializeFirestore(app, { localCache: m.persistentLocalCache({ tabManager: m.persistentMultipleTabManager() }) });
    fs = m;
  }
  return fs;
}

// hooks: getS(), setS(s), user(u|null), error(e), syncedUid(), setSyncedUid(uid|null), dirty(), setDirty(bool), status(meta), redirecting()
export function start(config, h) {
  hooks = h;
  app = initializeApp(config);
  auth = getAuth(app);
  auth.languageCode = 'pt';
  getRedirectResult(auth).catch(e => hooks.error(e));
  onAuthStateChanged(auth, u => { connect(u).catch(e => hooks.error(e)); });
}

async function connect(u) {
  if (unsub) { unsub(); unsub = null; }
  ref = null;
  hooks.user(u);
  if (!u) return;
  const f = await store();
  if (auth.currentUser !== u) return;
  const myRef = f.doc(db, 'users', u.uid);
  ref = myRef;
  // Na primeira vez neste aparelho (ou com mudanças que não chegaram na nuvem), junta o progresso local com o da conta.
  const trusted = hooks.syncedUid() === u.uid && !hooks.dirty();
  if (!trusted) {
    let remote; // null = conta sem progresso; undefined = sem internet
    try { const s = await f.getDocFromServer(myRef); remote = s.exists() ? cleanState(s.data()) : null; } catch (e) { remote = undefined; }
    if (ref !== myRef) return;
    const local = cleanState(hooks.getS());
    if (remote !== undefined) {
      const merged = remote ? mergeStates(remote, local) : local;
      if (!remote || !sameState(merged, remote)) {
        hooks.setDirty(true);
        // Mesmo ano: merge só acrescenta, sem apagar o que outro aparelho salvou. Ano diferente: grava tudo.
        const data = { ...merged, t: f.serverTimestamp() };
        const w = remote && remote.y === merged.y ? f.setDoc(myRef, data, { merge: true }) : f.setDoc(myRef, data);
        w.catch(e => hooks.error(e));
      }
      hooks.setS(merged);
    } else if (Object.keys(local.p).length) {
      // Sem internet agora: manda o progresso deste ano, e a nuvem junta quando a conexão voltar.
      hooks.setDirty(true);
      f.setDoc(myRef, { p: local.p, t: f.serverTimestamp() }, { merge: true }).catch(e => hooks.error(e));
    }
    hooks.setSyncedUid(u.uid);
  }
  unsub = f.onSnapshot(myRef, { includeMetadataChanges: true }, s => {
    if (ref !== myRef) return;
    if (s.exists()) hooks.setS(cleanState(s.data()));
    if (!s.metadata.hasPendingWrites && !s.metadata.fromCache) hooks.setDirty(false);
    hooks.status(s.metadata);
  }, e => hooks.error(e));
}

// Salva um dia (k) ou, sem k, o estado inteiro (zerar, marcar todos, importar, ano novo).
export function push(s, k) {
  if (!ref || !fs) return false;
  hooks.setDirty(true);
  let w;
  if (k) { const m = (s.p[k] | 0) & 15; w = fs.setDoc(ref, { p: { [k]: m || fs.deleteField() }, t: fs.serverTimestamp() }, { merge: true }); }
  else w = fs.setDoc(ref, { ...cleanState(s), t: fs.serverTimestamp() });
  w.catch(e => hooks.error(e));
  return true;
}

export async function login() {
  const prov = new GoogleAuthProvider();
  prov.setCustomParameters({ prompt: 'select_account' });
  try { await signInWithPopup(auth, prov); }
  catch (e) {
    // Onde a janela de login não existe (alguns apps), entra pela página inteira.
    if (e && e.code === 'auth/operation-not-supported-in-this-environment') { hooks.redirecting(); return signInWithRedirect(auth, prov); }
    throw e;
  }
}

export function logout() { return signOut(auth); }

// Apaga o progresso da conta na nuvem (em todos os aparelhos) e sai.
export async function wipe() {
  if (!ref || !fs) throw Object.assign(new Error('sem conta'), { code: 'no-user' });
  const r = ref;
  if (unsub) { unsub(); unsub = null; }
  ref = null;
  await fs.deleteDoc(r);
  await signOut(auth);
}
