// Entry program for news-image-20261206 (Node 22, standard library only).
// The repository ships the finished front page as entry.png; this program
// validates it and copies it to the output directory. It performs no
// network access and writes the same bytes on every run.
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";

const PNG_MAGIC = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);
const MAX_BYTES = 1024 * 1024;
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;

// CRC-32 (IEEE 802.3) table, built once at startup.
const CRC_TABLE: Uint32Array = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) {
      c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    }
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(buf: Buffer): number {
  let crc = 0xffffffff;
  for (const byte of buf) {
    crc = CRC_TABLE[(crc ^ byte) & 0xff] ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}

function fail(message: string): never {
  throw new Error(`entry.png failed validation: ${message}`);
}

function validate(png: Buffer): void {
  if (png.length < 33) {
    fail("file is too short to be a PNG");
  }
  if (!png.subarray(0, 8).equals(PNG_MAGIC)) {
    fail("missing PNG signature");
  }
  if (png.length > MAX_BYTES) {
    fail(`size is ${png.length} bytes, over the 1 MiB limit`);
  }

  // Walk the whole chunk chain and check every chunk's CRC, so a file
  // with a corrupt chunk is rejected instead of copied through. The
  // first version only checked the magic, the IHDR tag, the dimensions
  // and the IEND trailer, and would have passed a PNG whose image
  // data chunk was damaged.
  let offset = 8;
  let seenIhdr = false;
  let seenIdat = false;
  let seenIend = false;
  while (offset + 8 <= png.length) {
    const length = png.readUInt32BE(offset);
    const type = png.subarray(offset + 4, offset + 8).toString("latin1");
    const dataStart = offset + 8;
    const dataEnd = dataStart + length;
    const crcEnd = dataEnd + 4;
    if (crcEnd > png.length) {
      fail(`chunk ${type} runs past the end of the file`);
    }
    const storedCrc = png.readUInt32BE(dataEnd);
    const actualCrc = crc32(png.subarray(offset + 4, dataEnd));
    if (storedCrc !== actualCrc) {
      fail(`chunk ${type} has a bad CRC`);
    }
    if (!seenIhdr) {
      if (type !== "IHDR") {
        fail("first chunk is not IHDR");
      }
      if (length !== 13) {
        fail("IHDR has the wrong length");
      }
      const width = png.readUInt32BE(16);
      const height = png.readUInt32BE(20);
      if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
        fail(`dimensions are ${width}x${height}, expected 1024x1024`);
      }
      const bitDepth = png[24];
      const colorType = png[25];
      if (bitDepth !== 8 || colorType !== 2) {
        fail(
          `expected 8-bit RGB, got bit depth ${bitDepth}, ` +
            `color type ${colorType}`,
        );
      }
      seenIhdr = true;
    }
    if (type === "IDAT") {
      seenIdat = true;
    }
    if (type === "IEND") {
      if (length !== 0) {
        fail("IEND has a nonzero length");
      }
      if (crcEnd !== png.length) {
        fail("trailing bytes after IEND");
      }
      seenIend = true;
      break;
    }
    offset = crcEnd;
  }
  if (!seenIhdr) {
    fail("no IHDR chunk");
  }
  if (!seenIdat) {
    fail("no IDAT chunk (no image data)");
  }
  if (!seenIend) {
    fail("missing IEND trailer, file looks truncated");
  }
}

async function main(): Promise<void> {
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "output";
  const here = new URL("./entry.png", import.meta.url);
  const png = await readFile(here);
  validate(png);
  await mkdir(outDir, { recursive: true });
  const target = join(outDir, "entry.png");
  await writeFile(target, png);
  console.log(`wrote ${target} (${png.length} bytes)`);
}

await main();
