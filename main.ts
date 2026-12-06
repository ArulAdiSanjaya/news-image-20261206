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
  // IHDR must be the first chunk, with the expected dimensions.
  if (png.subarray(12, 16).toString("latin1") !== "IHDR") {
    fail("first chunk is not IHDR");
  }
  const width = png.readUInt32BE(16);
  const height = png.readUInt32BE(20);
  if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
    fail(`dimensions are ${width}x${height}, expected 1024x1024`);
  }
  // The file must end with a zero-length IEND chunk.
  const iendStart = png.length - 12;
  if (png.readUInt32BE(iendStart) !== 0) {
    fail("IEND has a nonzero length");
  }
  if (png.subarray(iendStart + 4, iendStart + 8).toString("latin1") !== "IEND") {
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
