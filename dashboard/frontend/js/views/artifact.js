// Full-page lab artifact reader. The file card embeds a fitted iframe preview;
// this route is the fullscreen presentation inside dashboard chrome (like /image).

import { empty, h, setTitle } from "../ui.js";

const BYTE_PREFIXES = ["/raw/"];
const ARTIFACT_EXT = /\.html?$/i;

export function artifactBytePath(src) {
  if (!src || !src.startsWith("/") || src.startsWith("//")) return null;
  let url;
  try {
    url = new URL(src, "http://dashboard.local");
  } catch {
    return null;
  }
  if (url.origin !== "http://dashboard.local") return null;
  const path = url.pathname;
  if (!ARTIFACT_EXT.test(path) || path.split("/").includes("..")) return null;
  if (!BYTE_PREFIXES.some((prefix) => path.startsWith(prefix))) return null;
  // Lab interactive demos only: labs/<id>/artifacts/<file>.html
  const rel = path.startsWith("/raw/") ? path.slice("/raw/".length) : "";
  const parts = rel.split("/");
  if (parts[0] !== "labs" || parts.length < 4 || parts[2] !== "artifacts") return null;
  return path;
}

export function artifactReaderHref(src, back) {
  const params = new URLSearchParams();
  params.set("src", src);
  if (back) params.set("back", back);
  return `/artifact?${params.toString()}`;
}

function safeBack(value) {
  if (!value || !value.startsWith("/") || value.startsWith("//") || value.includes("\\")) return "";
  if (value.split(/[?#]/, 1)[0].split("/").includes("..")) return "";
  return value;
}

function fallbackBack(src) {
  const raw = src.match(/^\/raw\/(.+)$/);
  if (!raw) return "/labs";
  let rel = raw[1];
  try { rel = decodeURIComponent(rel); } catch { /* keep */ }
  const parts = rel.split("/");
  if (parts[0] === "labs" && parts[1]) {
    return `/labs/${parts[1]}?file=artifacts`;
  }
  const slash = rel.lastIndexOf("/");
  return slash > 0 ? `/files/${rel.slice(0, slash)}` : "/files";
}

function fileTitle(src) {
  const name = src.split("/").pop() || "artifact";
  try { return decodeURIComponent(name); } catch { return name; }
}

export async function render({ query }) {
  const src = query.get("src") || "";
  const path = artifactBytePath(src);
  const back = safeBack(query.get("back") || "") || (path ? fallbackBack(path) : "/labs");
  if (!path) {
    setTitle("Artifact");
    return h("div", { class: "page" },
      empty("This artifact cannot be opened", "Only lab HTML under labs/<id>/artifacts/ is supported."));
  }

  const title = fileTitle(path);
  setTitle(title, "Artifact");
  return h("div", { class: "doc-reader artifact-reader" },
    h("div", { class: "doc-reader-bar" },
      h("a", { href: back }, "Back"),
      h("div", { class: "doc-reader-title", title }, title),
      h("span", { class: "muted small" }, "lab artifact")),
    h("div", { class: "artifact-reader-stage" },
      h("iframe", {
        class: "artifact-reader-frame",
        src: path,
        title,
        allow: "fullscreen",
      })));
}
