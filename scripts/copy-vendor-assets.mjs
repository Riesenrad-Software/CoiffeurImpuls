import { copyFileSync, mkdirSync, readFileSync, rmSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const projectRoot = join(dirname(fileURLToPath(import.meta.url)), "..");
const quillDir = join(projectRoot, "node_modules", "quill");
const targetDir = join(projectRoot, "static", "vendor", "quill");

const approvedQuillVersion = "2.0.3";
const quillVersion = JSON.parse(
  readFileSync(join(quillDir, "package.json"), "utf8"),
).version;

if (quillVersion !== approvedQuillVersion) {
  throw new Error(
    `Expected approved Quill ${approvedQuillVersion}, found ${quillVersion}.`,
  );
}

const assets = [
  ["dist/quill.js", "quill.js"],
  ["dist/quill.snow.css", "quill.snow.css"],
  ["dist/quill.js.LICENSE.txt", "quill.js.LICENSE.txt"],
  ["LICENSE", "LICENSE"],
];

rmSync(targetDir, { recursive: true, force: true });
mkdirSync(targetDir, { recursive: true });

for (const [source, target] of assets) {
  copyFileSync(join(quillDir, source), join(targetDir, target));
}

console.log(`Copied Quill ${approvedQuillVersion} vendor assets to static/vendor/quill/`);
