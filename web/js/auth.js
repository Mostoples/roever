/* ROEVER Auth — Firebase Authentication (Email/Password) bila tersedia; fallback mode demo lokal
   (akun di localStorage, password di-hash PBKDF2-SHA256 100k iterasi) bila offline atau provider belum aktif.
   Catatan: peran disimpan di sisi klien (displayName "Nama::peran"); untuk RBAC produksi gunakan custom claims/Firestore rules. */
(function () {
  const KU = "roever.users", KS = "roever.session", KL = "roever.lock";
  const ROLES = { admin: "Admin", operator: "Operator", warga: "Warga" };
  const DEMO = [
    { email: "admin@roever.id", name: "Admin ROEVER", role: "admin", pass: "roever2026" },
    { email: "operator@roever.id", name: "Operator Desa", role: "operator", pass: "operator2026" },
    { email: "warga@roever.id", name: "Warga Desa", role: "warga", pass: "warga2026" },
  ];
  const store = {
    get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} },
    del(k) { try { localStorage.removeItem(k); } catch {} },
  };
  const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join("");
  async function hash(pass, salt) {
    if (!crypto.subtle) {               // fallback non-secure context
      let h = 2166136261; for (const c of salt + pass) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return "fnv" + (h >>> 0).toString(16);
    }
    const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(pass), "PBKDF2", false, ["deriveBits"]);
    return hex(await crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt: new TextEncoder().encode(salt), iterations: 100000 }, key, 256));
  }
  const salt = () => hex(crypto.getRandomValues(new Uint8Array(16)));

  async function seed() {
    const users = store.get(KU, []);
    for (const d of DEMO) if (!users.find(u => u.email === d.email)) {
      const s = salt(); users.push({ email: d.email, name: d.name, role: d.role, salt: s, hash: await hash(d.pass, s), created: Date.now(), demo: true });
    }
    store.set(KU, users);
  }
  function lockState() { const l = store.get(KL, { n: 0, until: 0 }); return l; }

  let FB = null, fbOff = false;
  try { if (window.firebase && window.ROEVER_FIREBASE) { firebase.apps.length || firebase.initializeApp(window.ROEVER_FIREBASE); FB = firebase.auth(); FB.useDeviceLanguage(); } } catch (e) { FB = null; }
  const useFB = () => FB && !fbOff && navigator.onLine !== false;
  const fallback = e => { if (/operation-not-allowed|network-request-failed|configuration-not-found|admin-restricted/.test(e.code || "")) { fbOff = true; console.warn("Firebase Auth tidak tersedia, pakai mode demo lokal:", e.code); return true; } return false; };
  const fbMsg = e => ({ "auth/wrong-password": "Email atau password salah.", "auth/invalid-credential": "Email atau password salah.", "auth/invalid-login-credentials": "Email atau password salah.",
    "auth/user-not-found": "Email atau password salah.", "auth/email-already-in-use": "Email sudah terdaftar.", "auth/invalid-email": "Format email tidak valid.",
    "auth/weak-password": "Password terlalu lemah.", "auth/too-many-requests": "Terlalu banyak percobaan. Coba lagi nanti." }[e.code] || "Gagal masuk: " + (e.code || e.message));
  function fbSession(user, remember, role, name) {
    const [n, r] = (user.displayName || "").split("::");
    const demo = DEMO.find(d => d.email === user.email);
    const sess = { email: user.email, name: name || n || user.email, role: demo ? demo.role : role || (ROLES[r] && r !== "admin" ? r : "warga"), uid: user.uid, via: "firebase",
      token: salt(), exp: Date.now() + (remember ? 7 * 864e5 : 8 * 36e5) };
    store.set(KS, sess);
    const users = store.get(KU, []); if (!users.find(u => u.email === sess.email)) { users.push({ email: sess.email, name: sess.name, role: sess.role, created: Date.now(), via: "firebase" }); store.set(KU, users); }
    return sess;
  }

  const Auth = window.Auth = {
    ROLES, DEMO, seed,
    async localRegister({ name, email, pass, role }) {
      email = email.trim().toLowerCase();
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) throw new Error("Format email tidak valid.");
      if (pass.length < 8 || !/\d/.test(pass) || !/[a-z]/i.test(pass)) throw new Error("Password minimal 8 karakter, berisi huruf dan angka.");
      if (role === "admin") throw new Error("Akun admin hanya dapat dibuat oleh admin.");
      const users = store.get(KU, []);
      if (users.find(u => u.email === email)) throw new Error("Email sudah terdaftar.");
      const s = salt(); users.push({ email, name: name.trim() || email, role: ROLES[role] ? role : "warga", salt: s, hash: await hash(pass, s), created: Date.now() });
      store.set(KU, users); return Auth.localLogin(email, pass, true);
    },
    async localLogin(email, pass, remember) {
      const l = lockState();
      if (l.until > Date.now()) throw new Error(`Terlalu banyak percobaan. Coba lagi dalam ${Math.ceil((l.until - Date.now()) / 1000)} detik.`);
      email = email.trim().toLowerCase();
      const u = store.get(KU, []).find(x => x.email === email);
      if (!u || (await hash(pass, u.salt)) !== u.hash) {
        l.n++; if (l.n >= 5) { l.until = Date.now() + 30000; l.n = 0; } store.set(KL, l);
        throw new Error("Email atau password salah.");
      }
      store.del(KL);
      const sess = { email: u.email, name: u.name, role: u.role, token: salt(), exp: Date.now() + (remember ? 7 * 864e5 : 8 * 36e5) };
      store.set(KS, sess); return sess;
    },
    session() { const s = store.get(KS, null); if (!s || s.exp < Date.now()) { store.del(KS); return null; } return s; },
    logout() { store.del(KS); const go = () => location.href = "login.html"; FB ? FB.signOut().then(go, go) : go(); },
    mode() { return FB && !fbOff ? "firebase" : "lokal"; },
    async register({ name, email, pass, role }) {
      email = email.trim().toLowerCase(); role = role === "operator" ? "operator" : "warga";
      if (!useFB()) return Auth.localRegister({ name, email, pass, role });
      if (pass.length < 8 || !/\d/.test(pass) || !/[a-z]/i.test(pass)) throw new Error("Password minimal 8 karakter, berisi huruf dan angka.");
      try {
        const c = await FB.createUserWithEmailAndPassword(email, pass);
        await c.user.updateProfile({ displayName: `${name.trim() || email}::${role}` });
        return fbSession(c.user, true, role, name);
      } catch (e) { if (fallback(e)) return Auth.localRegister({ name, email, pass, role }); throw new Error(fbMsg(e)); }
    },
    async login(email, pass, remember) {
      email = email.trim().toLowerCase();
      if (!useFB()) return Auth.localLogin(email, pass, remember);
      const demo = DEMO.find(d => d.email === email && d.pass === pass);
      try {
        const c = await FB.signInWithEmailAndPassword(email, pass); return fbSession(c.user, remember);
      } catch (e) {
        if (demo && /user-not-found|invalid-credential|invalid-login-credentials/.test(e.code || "")) {
          try {   // akun demo dibuat otomatis di Firebase saat pertama kali dipakai
            const c = await FB.createUserWithEmailAndPassword(email, pass);
            await c.user.updateProfile({ displayName: `${demo.name}::${demo.role}` }); return fbSession(c.user, remember, demo.role, demo.name);
          } catch (e2) { if (fallback(e2)) return Auth.localLogin(email, pass, remember); throw new Error(fbMsg(e2)); }
        }
        if (fallback(e)) return Auth.localLogin(email, pass, remember);
        throw new Error(fbMsg(e));
      }
    },
    guard() { const s = Auth.session(); if (!s) { location.replace("login.html?next=app"); return null; } return s; },
    users() { return store.get(KU, []).map(({ hash, salt, ...u }) => u); },
    setRole(email, role) {
      const s = Auth.session(); if (!s || s.role !== "admin") throw new Error("Hanya admin.");
      const users = store.get(KU, []); const u = users.find(x => x.email === email); if (u) u.role = role; store.set(KU, users);
    },
    removeUser(email) {
      const s = Auth.session(); if (!s || s.role !== "admin" || s.email === email) throw new Error("Tidak diizinkan.");
      store.set(KU, store.get(KU, []).filter(u => u.email !== email));
    },
  };
})();
