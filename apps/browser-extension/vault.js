"use strict";
async function vaultKey() {
  const db = await new Promise((resolve, reject) => {
    const req = indexedDB.open("credentials", 1);
    req.onupgradeneeded = () => req.result.createObjectStore("keys");
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
  try {
    const existing = await new Promise((resolve, reject) => {
      const req = db.transaction("keys").objectStore("keys").get("device");
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => reject(req.error);
    });
    if (existing) return existing;
    const key = await crypto.subtle.generateKey(
      { name: "AES-GCM", length: 256 },
      false,
      ["encrypt", "decrypt"],
    );
    await new Promise((resolve, reject) => {
      const tx = db.transaction("keys", "readwrite");
      tx.objectStore("keys").add(key, "device");
      tx.oncomplete = resolve;
      tx.onabort = () => reject(tx.error);
    });
    return key;
  } finally {
    db.close();
  }
}
async function protect(token) {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const bytes = await crypto.subtle.encrypt(
    { name: "AES-GCM", iv },
    await vaultKey(),
    new TextEncoder().encode(token),
  );
  return { iv: [...iv], data: [...new Uint8Array(bytes)] };
}
async function reveal(envelope) {
  const bytes = await crypto.subtle.decrypt(
    { name: "AES-GCM", iv: new Uint8Array(envelope.iv) },
    await vaultKey(),
    new Uint8Array(envelope.data),
  );
  return new TextDecoder().decode(bytes);
}
