/** Local wallpaper import. No file path, network request, or original image is retained. */
export const BACKGROUND_LIMITS = Object.freeze({
  inputBytes: 5 * 1024 * 1024,
  maxDimension: 8192,
  maxPixels: 20_000_000,
  outputWidth: 1920,
  outputHeight: 1080,
  outputChars: 1536 * 1024
});
const L = BACKGROUND_LIMITS;
const STORAGE_KEY = 'clickglass.background.v1';
const JPEG_PREFIX = 'data:image/jpeg;base64,';
const error = code => new Error(code);

function inputBytes(input) {
  if (input instanceof Uint8Array) {
    if (input.byteLength > L.inputBytes) throw error('backgroundSize');
    return input;
  }
  if (input instanceof ArrayBuffer) {
    if (input.byteLength > L.inputBytes) throw error('backgroundSize');
    return new Uint8Array(input);
  }
  if (Array.isArray(input)) {
    if (input.length > L.inputBytes) throw error('backgroundSize');
    for (const n of input) if (!Number.isInteger(n) || n < 0 || n > 255) throw error('backgroundType');
    return Uint8Array.from(input);
  }
  throw error('backgroundType');
}

function checkedSize(width, height) {
  if (!Number.isInteger(width) || !Number.isInteger(height) ||
      width < 1 || height < 1 || width > L.maxDimension || height > L.maxDimension ||
      width * height > L.maxPixels) throw error('backgroundDimensions');
  return {width, height};
}

/** Inspect raster headers before using a browser decoder; very large images never reach it. */
export function inspectBackground(input) {
  const bytes = inputBytes(input);
  const d = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  const has = (at, sig) => at >= 0 && at + sig.length <= bytes.length &&
    sig.every((n, i) => bytes[at + i] === n);
  const tag = (at, value) => has(at, Array.from(value, c => c.charCodeAt(0)));
  const dimensions = (type, w, h) => ({type, ...checkedSize(w, h)});
  if (has(0,[137,80,78,71,13,10,26,10])) {
    if (bytes.length < 33 || d.getUint32(8) !== 13 || !tag(12,'IHDR')) throw error('backgroundDecode');
    const result = dimensions('image/png', d.getUint32(16), d.getUint32(20));
    // Reject APNG before image decode. Ordinary PNG begins its pixels at IDAT.
    for (let off = 33; off + 12 <= bytes.length;) {
      const len = d.getUint32(off);
      if (len > bytes.length - off - 12) throw error('backgroundDecode');
      if (tag(off + 4,'acTL')) throw error('backgroundType');
      if (tag(off + 4,'IDAT')) return result;
      off += len + 12;
    }
    throw error('backgroundDecode');
  }
  if (has(0,[255,216])) {
    let off = 2;
    while (off < bytes.length) {
      if (bytes[off++] !== 255) throw error('backgroundDecode');
      while (bytes[off] === 255) off++;
      const marker = bytes[off++];
      if (marker === 0xda || marker === 0xd9 || marker === 0 || off + 2 > bytes.length) break;
      if (marker === 1 || marker >= 0xd0 && marker <= 0xd7) continue;
      const len = d.getUint16(off);
      if (len < 2 || off + len > bytes.length) throw error('backgroundDecode');
      if (marker >= 0xc0 && marker <= 0xcf && ![0xc4,0xc8,0xcc].includes(marker)) {
        if (len < 8 || len !== 8 + 3 * bytes[off + 7]) throw error('backgroundDecode');
        return dimensions('image/jpeg', d.getUint16(off+5), d.getUint16(off+3));
      }
      off += len;
    }
    throw error('backgroundDecode');
  }
  if (tag(0,'RIFF') && tag(8,'WEBP')) {
    if (bytes.length < 20 || d.getUint32(4,true) + 8 !== bytes.length) throw error('backgroundDecode');
    const len = d.getUint32(16,true);
    if (len > bytes.length - 20 || len + (len % 2) > bytes.length - 20) throw error('backgroundDecode');
    if (tag(12,'VP8X')) {
      if (len !== 10) throw error('backgroundDecode');
      if (bytes[20] & 2) throw error('backgroundType');
      const u24 = at => bytes[at] + bytes[at+1]*256 + bytes[at+2]*65536;
      return dimensions('image/webp', 1 + u24(24), 1 + u24(27));
    }
    if (tag(12,'VP8L')) {
      if (len < 5 || bytes[20] !== 47) throw error('backgroundDecode');
      const bits = d.getUint32(21,true);
      if (bits >>> 29) throw error('backgroundDecode');
      return dimensions('image/webp', 1 + (bits & 0x3fff), 1 + ((bits >>> 14) & 0x3fff));
    }
    if (tag(12,'VP8 ')) {
      if (len < 10 || bytes[20] & 1 || !has(23,[157,1,42])) throw error('backgroundDecode');
      return dimensions('image/webp', d.getUint16(26,true) & 0x3fff, d.getUint16(28,true) & 0x3fff);
    }
    throw error('backgroundDecode');
  }
  throw error('backgroundType');
}

/** Normalize only local raster data through a fresh bounded canvas, stripping metadata and alpha. */
export async function prepareBackground(input) {
  if (typeof Blob !== 'undefined' && input instanceof Blob) {
    if (input.size > L.inputBytes) throw error('backgroundSize');
    try { input = await input.arrayBuffer(); } catch { throw error('backgroundDecode'); }
  }
  const bytes = inputBytes(input);
  const header = inspectBackground(bytes);
  let bitmap;
  try { bitmap = await createImageBitmap(new Blob([bytes], {type:header.type})); }
  catch { throw error('backgroundDecode'); }
  try {
    checkedSize(bitmap.width,bitmap.height);
    const fit = Math.min(1,L.outputWidth / bitmap.width,L.outputHeight / bitmap.height);
    let width = Math.max(1,Math.floor(bitmap.width * fit));
    let height = Math.max(1,Math.floor(bitmap.height * fit));
    const canvas = document.createElement('canvas');
    // Keep the final data URL small enough for storage, even with very detailed source photos.
    for (let pass = 0; pass < 4; pass++) {
      canvas.width = width;
      canvas.height = height;
      const ctx = canvas.getContext('2d',{alpha:false});
      if (!ctx) throw error('backgroundEncode');
      ctx.fillStyle = '#171c27';ctx.fillRect(0,0,width,height);
      ctx.drawImage(bitmap,0,0,width,height);
      for (const quality of [.82,.68,.52]) {
        const dataUrl = canvas.toDataURL('image/jpeg',quality);
        if (dataUrl.startsWith(JPEG_PREFIX) && dataUrl.length <= L.outputChars) {
          return {dataUrl,width,height};
        }
      }
      width = Math.max(1, Math.floor(width * .75));
      height = Math.max(1, Math.floor(height * .75));
    }
    throw error('backgroundEncode');
  } catch (err) {
    if (['backgroundDimensions','backgroundEncode'].includes(err?.message)) throw err;
    throw error('backgroundEncode');
  } finally {
    bitmap.close();
  }
}

// Treat persistent values as untrusted too. No arbitrary data, script, or remote URL reaches CSS.
function validateRecord(record) {
  try {
    const {dataUrl,width,height} = record || {};
    if (typeof dataUrl !== 'string' || dataUrl.length > L.outputChars ||
        !dataUrl.startsWith(JPEG_PREFIX) ||
        !Number.isInteger(width) || width < 1 || width > L.outputWidth ||
        !Number.isInteger(height) || height < 1 || height > L.outputHeight) throw Error();
    const encoded = dataUrl.slice(JPEG_PREFIX.length);
    if (encoded.length % 4 || !/^[A-Za-z0-9+/]+={0,2}$/.test(encoded)) throw Error();
    const bytes = Uint8Array.from(atob(encoded), ch => ch.charCodeAt(0));
    const header = inspectBackground(bytes);
    if (header.type !== 'image/jpeg' || header.width !== width || header.height !== height) throw Error();
    return {dataUrl,width,height};
  } catch { throw error('backgroundInvalid'); }
}

export function loadBackground(storage) {
  try {
    const raw = (storage ?? globalThis.localStorage).getItem(STORAGE_KEY);
    if (typeof raw !== 'string' || raw.length > L.outputChars + 128) return null;
    return validateRecord(JSON.parse(raw));
  } catch { return null; }
}

export function saveBackground(record, storage) {
  const clean = validateRecord(record);
  try { (storage ?? globalThis.localStorage).setItem(STORAGE_KEY, JSON.stringify(clean)); }
  catch { throw error('backgroundStorage'); }
  return clean;
}

export function clearBackground(storage) {
  try { (storage ?? globalThis.localStorage).removeItem(STORAGE_KEY); }
  catch { throw error('backgroundStorage'); }
}
