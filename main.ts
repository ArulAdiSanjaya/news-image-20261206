// Entry point for the news-image-20261206 entry.
//
// Reads the front page this repository ships (entry.png, drawn by
// render.py), checks the whole PNG byte by byte — magic, every chunk
// and its CRC-32, header fields, size and dimensions — then copies it
// to $MAKEFUN_OUTPUT_DIR/entry.png (default ./out). No network, no
// dependencies, deterministic: the same input bytes always produce
// the same output bytes.

import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SOURCE = join(HERE, "entry.png");
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? join(HERE, "out");
const MAX_BYTES = 1048576;
const WANT_WIDTH = 1024;
const WANT_HEIGHT = 1024;

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

// CRC-32 (IEEE 802.3, polynomial 0xedb88320), built once at startup.
const CRC_TABLE: Uint32Array = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n += 1) {
    let c = n;
    for (let k = 0; k < 8; k += 1) {
      c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    }
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(buf: Buffer): number {
  let c = 0xffffffff;
  for (let i = 0; i < buf.length; i += 1) {
    c = CRC_TABLE[(c ^ buf[i]) & 0xff] ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}

function fail(message: string): never {
  console.error(`entry check failed: ${message}`);
  process.exit(1);
}

function checkPng(bytes: Buffer): void {
  if (bytes.length < 8 || !bytes.subarray(0, 8).equals(PNG_MAGIC)) {
    fail("not a PNG (bad magic bytes)");
  }
  if (bytes.length > MAX_BYTES) {
    fail(`file is ${bytes.length} bytes, over the 1 MiB limit`);
  }

  let pos = 8;
  let seenIhdr = false;
  let seenIdat = false;
  let seenIend = false;
  let width = 0;
  let height = 0;

  while (pos + 8 <= bytes.length) {
    const dataLen = bytes.readUInt32BE(pos);
    const type = bytes.subarray(pos + 4, pos + 8).toString("latin1");
    const dataStart = pos + 8;
    const dataEnd = dataStart + dataLen;
    const crcEnd = dataEnd + 4;
    if (crcEnd > bytes.length) {
      fail(`chunk ${type} at offset ${pos} runs past the end of the file`);
    }
    const stored = bytes.readUInt32BE(dataEnd);
    const actual = crc32(bytes.subarray(pos + 4, dataEnd));
    if (stored !== actual) {
      fail(
        `chunk ${type} at offset ${pos} has a bad CRC-32 ` +
          `(stored ${stored.toString(16)}, computed ${actual.toString(16)})`,
      );
    }

    if (type === "IHDR") {
      if (seenIhdr) fail("two IHDR chunks");
      if (dataLen !== 13) fail(`IHDR is ${dataLen} bytes, expected 13`);
      seenIhdr = true;
      width = bytes.readUInt32BE(dataStart);
      height = bytes.readUInt32BE(dataStart + 4);
      const bitDepth = bytes[dataStart + 8];
      const colorType = bytes[dataStart + 9];
      const compression = bytes[dataStart + 10];
      const filter = bytes[dataStart + 11];
      const interlace = bytes[dataStart + 12];
      if (bitDepth !== 8) fail(`IHDR bit depth is ${bitDepth}, expected 8`);
      if (colorType !== 2) {
        fail(`IHDR color type is ${colorType}, expected 2 (truecolor RGB)`);
      }
      if (compression !== 0) fail(`IHDR compression method is ${compression}`);
      if (filter !== 0) fail(`IHDR filter method is ${filter}`);
      if (interlace !== 0) fail(`IHDR interlace method is ${interlace}`);
    } else if (type === "IDAT") {
      if (!seenIhdr) fail("IDAT appears before IHDR");
      seenIdat = true;
    } else if (type === "IEND") {
      if (dataLen !== 0) fail(`IEND carries ${dataLen} bytes, expected 0`);
      if (crcEnd !== bytes.length) {
        fail(`${bytes.length - crcEnd} trailing byte(s) after IEND`);
      }
      seenIend = true;
      pos = crcEnd;
      break;
    } else if (!seenIhdr) {
      fail(`first chunk is ${type}, expected IHDR`);
    }

    pos = crcEnd;
  }

  if (!seenIhdr) fail("no IHDR chunk");
  if (!seenIdat) fail("no IDAT chunk");
  if (!seenIend) fail("no IEND chunk (truncated file)");
  if (pos !== bytes.length) fail("bytes remain after the final chunk");
  if (width !== WANT_WIDTH || height !== WANT_HEIGHT) {
    fail(`dimensions are ${width}x${height}, expected 1024x1024`);
  }
}

function main(): void {
  const bytes = readFileSync(SOURCE);
  checkPng(bytes);
  mkdirSync(OUT_DIR, { recursive: true });
  const target = join(OUT_DIR, "entry.png");
  writeFileSync(target, bytes);
  console.log(
    `wrote ${target} (${bytes.length} bytes, 1024x1024 PNG, checks passed)`,
  );
}

main();
