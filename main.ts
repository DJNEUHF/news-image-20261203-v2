import { execFileSync } from "node:child_process";
import {
  copyFileSync,
  existsSync,
  mkdirSync,
  readFileSync,
  statSync,
} from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const REPO_DIR = dirname(fileURLToPath(import.meta.url));
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? join(REPO_DIR, "out");
const OUTPUT_FILE = join(OUTPUT_DIR, "entry.png");
const BUNDLED_FILE = join(REPO_DIR, "entry.png");
const DRAW_SCRIPT = join(REPO_DIR, "draw.py");

const MAX_BYTES = 1024 * 1024;
const MAX_DIMENSION = 1024;

const PNG_MAGIC = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);
const JPEG_MAGIC = Buffer.from([0xff, 0xd8, 0xff]);

function runDraw(): boolean {
  try {
    mkdirSync(OUTPUT_DIR, { recursive: true });
    execFileSync("python3", [DRAW_SCRIPT], {
      cwd: REPO_DIR,
      stdio: "inherit",
      env: { ...process.env, MAKEFUN_OUTPUT_DIR: OUTPUT_DIR },
    });
    if (existsSync(OUTPUT_FILE)) {
      return true;
    }
    console.warn(
      "draw.py finished but no entry.png appeared in the output directory.",
    );
    return false;
  } catch (error) {
    const detail = error instanceof Error ? error.message : String(error);
    console.warn(`draw.py failed: ${detail}`);
    return false;
  }
}

function checkImage(path: string): void {
  const data = readFileSync(path);
  if (data.length > MAX_BYTES) {
    console.warn(
      `warning: ${path} is ${data.length} bytes, over the 1 MiB limit.`,
    );
  }
  const isPng = data.subarray(0, PNG_MAGIC.length).equals(PNG_MAGIC);
  const isJpeg = data.subarray(0, JPEG_MAGIC.length).equals(JPEG_MAGIC);
  if (!isPng && !isJpeg) {
    console.warn(
      `warning: ${path} does not start with a PNG or JPEG magic number.`,
    );
    return;
  }
  if (isPng && data.length >= 24) {
    const width = data.readUInt32BE(16);
    const height = data.readUInt32BE(20);
    if (width > MAX_DIMENSION || height > MAX_DIMENSION) {
      console.warn(
        `warning: PNG is ${width}x${height}, over the ${MAX_DIMENSION}px limit.`,
      );
    }
  }
}

function main(): void {
  mkdirSync(OUTPUT_DIR, { recursive: true });
  let ready = runDraw();
  if (!ready) {
    if (existsSync(BUNDLED_FILE)) {
      console.log(
        "Falling back to the bundled entry.png shipped with the repo.",
      );
      copyFileSync(BUNDLED_FILE, OUTPUT_FILE);
      ready = true;
    } else {
      console.error(
        "error: draw.py failed and no bundled entry.png is available.",
      );
      process.exit(1);
    }
  }
  checkImage(OUTPUT_FILE);
  const size = statSync(OUTPUT_FILE).size;
  console.log(`Wrote ${OUTPUT_FILE} (${size} bytes).`);
}

main();
