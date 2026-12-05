"use strict";

const byId = id => document.getElementById(id);
const value = id => byId(id).value;
const status = (id, message) => { byId(id).textContent = message; };
const object = data => data && typeof data === "object" && !Array.isArray(data);
const styleIdPattern = /^[\p{L}\p{N}_-]{1,80}$/u;
const styles = new Map();
const defaultShotbook = {
  project_id: "", style_id: "",
  canvas: { width: 1080, height: 1920, fps: 60 },
  audio: { source_path: "", duration_sec: 0, target_lufs: -16, ground_truth_script_aligned: false },
  script_text: "", source_notes: "", shots: []
};
let shotbook = structuredClone(defaultShotbook);
let selectedStyle = "";
let selectedDocument = "standard";
let shotSequence = 0;

function node(tag, text, className) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (className) element.className = className;
  return element;
}

function showTab(id) {
  for (const button of document.querySelectorAll("nav [data-tab]")) {
    const current = button.dataset.tab === id;
    if (current) button.setAttribute("aria-current", "page");
    else button.removeAttribute("aria-current");
    byId(button.dataset.tab).hidden = !current;
  }
  if (id === "qa" && !value("truth")) byId("truth").value = value("script");
}

function titleOf(style) {
  return style.content.match(/^#\s+(.+)$/m)?.[1] || style.title || style.style_id;
}

function renderStyles() {
  const query = value("styleSearch").trim().toLowerCase();
  const hits = Array.from(styles.values()).filter(style =>
    [style.style_id, titleOf(style), style.content,
      ...(style.documents || []).flatMap(doc => [doc.label, doc.content]),
      ...(style.videos || []).map(video => video.title)
    ].some(text => text.toLowerCase().includes(query))
  );
  status("styleCount", hits.length ? `${hits.length} 个风格` : "没有找到匹配的风格");
  byId("styleList").replaceChildren(...hits.map(style => {
    const button = node("button", titleOf(style), "secondary style-option");
    button.append(node("small", style.style_id));
    button.setAttribute("aria-pressed", String(style.style_id === selectedStyle));
    button.onclick = () => selectStyle(style.style_id);
    return button;
  }));
}

function renderSpec(content) {
  renderMarkdown(byId("stylePreview"), content);
}

const assetUrl = path => new URL(`../${path}`, location.href).href;

function selectDocument(id) {
  const style = styles.get(selectedStyle);
  const original = { id: "standard", label: "标准风格 MD", path: style.path, content: style.content };
  const documents = [original, ...(style.documents || [])];
  const match = documents.find(item => item.id === id) || original;
  selectedDocument = match.id;
  setEditor(false);
  byId("toggleEditor").hidden = selectedDocument !== "standard";
  byId("styleDocuments").replaceChildren(...documents.map(item => {
    const button = node("button", item.label, "secondary");
    button.setAttribute("aria-pressed", String(item.id === selectedDocument));
    button.onclick = () => selectDocument(item.id);
    return button;
  }));
  const link = byId("downloadDocument");
  link.hidden = !match.path;
  if (match.path) link.href = assetUrl(match.path);
  renderSpec(match.content);
}

function videoElement(example) {
  if (example.youtube_id) {
    const frame = node("iframe");
    frame.title = example.title;
    frame.loading = "lazy";
    frame.allowFullscreen = true;
    frame.allow = "encrypted-media; picture-in-picture";
    frame.referrerPolicy = "strict-origin-when-cross-origin";
    frame.src = `https://www.youtube-nocookie.com/embed/${example.youtube_id}`;
    return frame;
  }
  const video = node("video");
  video.src = assetUrl(example.path);
  video.controls = true;
  video.playsInline = true;
  video.preload = "metadata";
  video.width = example.width;
  video.height = example.height;
  video.setAttribute("aria-label", example.title);
  return video;
}

function renderVideos(style) {
  const videos = style.videos || [];
  byId("styleSamples").hidden = !videos.length;
  byId("styleVideos").replaceChildren(...videos.map(example => {
    const card = node("figure", undefined, "video-case");
    const video = videoElement(example);
    if (example.youtube_id) card.classList.add("external-video");
    const info = node("figcaption");
    const metrics = [`${example.duration_sec} 秒`, `${example.width} × ${example.height}`];
    if (example.fps) metrics.push(`${example.fps} fps`);
    if (example.youtube_id) metrics.push("网页播放器观测");
    info.append(node("h4", example.title));
    info.append(node("p", metrics.join(" · "), "muted"));
    const actions = node("div", undefined, "toolbar");
    const source = node("button", "查看本视频源稿", "secondary");
    source.onclick = () => {
      selectDocument(example.document_id);
      byId("docBar").scrollIntoView({ block: "nearest" });
      byId("styleDocuments").querySelector('[aria-pressed="true"]')?.focus({ preventScroll: true });
    };
    const link = node("a", example.youtube_id ? "在 YouTube 打开" : "下载原视频");
    if (example.youtube_id) {
      link.href = `https://www.youtube.com/watch?v=${example.youtube_id}`;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
    } else {
      link.href = video.src;
      link.download = "";
    }
    actions.append(source, link);
    info.append(actions);
    card.append(video, info);
    return card;
  }));
}

function renderDownloads(style) {
  const files = style.downloads || [];
  byId("styleDeliverables").hidden = !files.length;
  byId("styleDownloads").replaceChildren(...files.map(file => {
    const item = node("li");
    const link = node("a", file.label, "secondary");
    link.href = assetUrl(file.path);
    link.download = "";
    item.append(link);
    return item;
  }));
}

function selectStyle(id) {
  const style = styles.get(id);
  if (!style) return;
  selectedStyle = id;
  byId("styleEditor").value = style.content;
  status("styleTitle", titleOf(style));
  status("stylePath", style.path || `templates/${id}/style_spec.md`);
  renderVideos(style);
  renderDownloads(style);
  selectDocument("standard");
  renderStyles();
  status("styleStatus", "");
}

function setEditor(open) {
  byId("styleEditor").hidden = !open;
  byId("stylePreview").hidden = open;
  byId("toggleEditor").setAttribute("aria-expanded", String(open));
  status("toggleEditor", open ? "预览完整规格" : "编辑 Markdown");
}

function putStyle(id, content) {
  if (!styleIdPattern.test(id)) throw Error("请使用有效的风格 ID。");
  if (typeof content !== "string" || !content.trim()) throw Error("风格 Markdown 不能为空。");
  styles.set(id, { ...styles.get(id), style_id: id, content });
  byId("styleSearch").value = "";
  selectStyle(id);
}

async function request(url, data) {
  const init = data === undefined ? {} : {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data)
  };
  const response = await fetch(url, init);
  const json = await response.json().catch(() => null);
  if (!response.ok || !json) throw Error(json?.error || `读取失败（HTTP ${response.status}）。`);
  return json;
}

function payload() {
  return {
    ...shotbook,
    project_id: value("projectId").trim(), style_id: value("shotStyle").trim(),
    script_text: value("script"), source_notes: value("sources"),
    audio: {
      ...shotbook.audio, source_path: value("audioPath"),
      duration_sec: Number(value("audioDuration")),
      ground_truth_script_aligned: byId("aligned").checked
    }
  };
}

function loadShotbook(data) {
  if (!object(data) || !Array.isArray(data.shots) || data.shots.some(shot => !object(shot))) {
    throw Error("分镜文件需要包含有效的 shots 数组。");
  }
  const next = { ...structuredClone(defaultShotbook), ...data };
  next.canvas = { ...defaultShotbook.canvas, ...data.canvas };
  next.audio = { ...defaultShotbook.audio, ...data.audio };
  const ids = new Set();
  next.shots = data.shots.map(shot => {
    if (typeof shot.shot_id !== "string" || !shot.shot_id || ids.has(shot.shot_id)) {
      throw Error("分镜 ID 必须为非空文字且不能重复。");
    }
    ids.add(shot.shot_id);
    return { ...shot, payload: object(shot.payload) ? shot.payload : {} };
  });
  shotbook = next;
  byId("projectId").value = next.project_id;
  byId("shotStyle").value = next.style_id;
  byId("script").value = next.script_text;
  byId("sources").value = next.source_notes;
  byId("audioPath").value = next.audio.source_path;
  byId("audioDuration").value = next.audio.duration_sec || "";
  byId("aligned").checked = next.audio.ground_truth_script_aligned === true;
  const { width, height, fps } = next.canvas;
  status("canvasSize", `${width} × ${height} · ${fps} fps`);
  renderShots();
}

function editField(label, key, shot, kind = "text") {
  const wrapper = node("label", label);
  const field = node(Array.isArray(kind) ? "select" : "input");
  if (Array.isArray(kind)) {
    for (const option of kind) field.append(node("option", option));
  } else {
    field.type = kind;
    if (kind === "number") {
      field.min = "0";
      field.step = "1";
    }
  }
  field.value = shot[key] ?? "";
  field.oninput = () => {
    shot[key] = kind === "number" ? (field.value === "" ? null : field.valueAsNumber) : field.value;
  };
  wrapper.append(field);
  return wrapper;
}

function moveShot(index, target) {
  const [shot] = shotbook.shots.splice(index, 1);
  if (target !== null) shotbook.shots.splice(target, 0, shot);
  renderShots();
}

function renderShots() {
  const box = byId("shots");
  box.replaceChildren();
  if (!shotbook.shots.length) box.append(node("p", "新增第一个镜头，或在 Skill 交接页导入分镜。", "muted"));
  shotbook.shots.forEach((shot, index) => {
    const article = node("article", undefined, "shot");
    const head = node("div", undefined, "detail-heading");
    const buttons = node("div", undefined, "toolbar");
    const actions = [["上移", index - 1], ["下移", index + 1], ["删除", null]];
    for (const [label, target] of actions) {
      const button = node("button", label, "secondary");
      button.disabled = target !== null && (target < 0 || target >= shotbook.shots.length);
      button.setAttribute("aria-label", `${label}镜头 ${shot.shot_id}`);
      button.onclick = () => moveShot(index, target);
      buttons.append(button);
    }
    head.append(node("strong", shot.shot_id), buttons);
    const fields = node("div", undefined, "shot-fields");
    fields.append(
      editField("镜头类型", "role", shot, ["A-roll", "B-roll", "Overlay"]),
      editField("卡型 ID", "archetype", shot),
      editField("触发关键词", "trigger_keyword", shot),
      editField("起始（毫秒）", "start_ms", shot, "number"),
      editField("结束（毫秒）", "end_ms", shot, "number"),
      editField("镜头备注", "note", shot)
    );
    article.append(head, fields);
    box.append(article);
  });
}

function readyShotbook() {
  const data = payload();
  if (!data.project_id || !styleIdPattern.test(data.style_id) || !data.shots.length) {
    throw Error("请填写项目 ID、风格 ID，并添加至少一个镜头。");
  }
  for (const shot of data.shots) {
    if (!shot.archetype?.trim() || !shot.trigger_keyword?.trim()) {
      throw Error(`请补全镜头 ${shot.shot_id} 的卡型和触发关键词。`);
    }
    const { start_ms: start, end_ms: end } = shot;
    if (start == null && end == null) continue;
    if (!Number.isInteger(start) || !Number.isInteger(end) || start < 0 || end <= start) {
      throw Error(`镜头 ${shot.shot_id} 的起止时间需成对填写，且结束晚于开始。`);
    }
  }
  return data;
}

function download(name, text, type = "application/json") {
  const link = node("a");
  const url = URL.createObjectURL(new Blob([text], { type }));
  link.href = url;
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function downloadJSON(name, data) {
  download(name, JSON.stringify(data, null, 2) + "\n");
}

function action(id, statusId, handler) {
  byId(id).addEventListener("click", async () => {
    try {
      status(statusId, "");
      await handler();
    } catch (error) {
      status(statusId, error.message);
    }
  });
}

async function init() {
  loadShotbook(defaultShotbook);
  let library;
  try {
    if (["127.0.0.1", "localhost"].includes(location.hostname)) {
      library = await request("/api/templates").catch(() => null);
    }
    library ??= await request("./templates.json");
    for (const style of library.templates) styles.set(style.style_id, style);
    const requested = new URLSearchParams(location.search).get("style");
    const withVideo = library.templates.find(template => template.videos?.some(video => video.path))
      || library.templates.find(template => template.videos?.length);
    selectStyle(styles.has(requested) ? requested : (withVideo?.style_id || styles.keys().next().value));
    const local = library.mode === "local";
    status("mode", local ? "本地工作台" : "GitHub 网页工作台");
    for (const control of document.querySelectorAll("[data-local]")) control.hidden = !local;
    if (local) {
      const saved = await request("/api/shotbook");
      if (saved.project_id || saved.shots?.length) loadShotbook(saved);
    }
  } catch (error) {
    status("mode", "加载数据时发生错误");
    status("styleStatus", error.message);
  }
}

for (const button of document.querySelectorAll("nav [data-tab]")) {
  button.onclick = () => showTab(button.dataset.tab);
}
document.querySelector(".brand").onclick = event => {
  event.preventDefault();
  showTab("kb");
};

byId("styleSearch").oninput = renderStyles;
byId("toggleEditor").onclick = () => setEditor(byId("styleEditor").hidden);
byId("styleEditor").oninput = () => {
  if (!selectedStyle) return;
  const style = styles.get(selectedStyle);
  style.content = value("styleEditor");
  status("styleTitle", titleOf(style));
  renderSpec(style.content);
  renderStyles();
};
action("useStyle", "styleStatus", () => {
  if (!selectedStyle) throw Error("请选择风格。");
  byId("shotStyle").value = selectedStyle;
  showTab("shotbook");
});
action("exportStyle", "styleStatus", () => {
  if (!selectedStyle || !value("styleEditor").trim()) throw Error("请选择风格并填写规格。");
  download(`${selectedStyle}.style_spec.md`, value("styleEditor"), "text/markdown;charset=utf-8");
});
action("copyStyle", "styleStatus", () => {
  const id = value("styleCopyId").trim();
  if (styles.has(id)) throw Error("此风格 ID 已存在。");
  putStyle(id, value("styleEditor"));
  status("styleStatus", "已建立新风格草稿。");
});
byId("styleFile").onchange = async event => {
  const file = event.target.files[0];
  if (!file) return;
  try {
    const id = value("styleCopyId").trim() || file.name.replace(/(?:\.style_spec)?\.md$/i, "");
    if (styles.has(id)) throw Error("此风格 ID 已存在。请填写新 ID，或用交接包恢复同 ID 草稿。");
    putStyle(id, await file.text());
    status("styleStatus", "已导入风格草稿。");
  } catch (error) {
    status("styleStatus", error.message);
  } finally {
    event.target.value = "";
  }
};
action("saveStyle", "styleStatus", async () => {
  const saved = await request("/api/templates", { style_id: selectedStyle, content: value("styleEditor") });
  status("styleStatus", `已保存到 ${saved.path}`);
});

byId("addShot").onclick = () => {
  let id;
  do { id = `S${String(++shotSequence).padStart(2, "0")}`; }
  while (shotbook.shots.some(shot => shot.shot_id === id));
  shotbook.shots.push({
    shot_id: id, role: "A-roll", archetype: "", trigger_keyword: "",
    start_ms: null, end_ms: null, payload: {}
  });
  renderShots();
};
action("saveShotbook", "shotStatus", async () => {
  const saved = await request("/api/shotbook", payload());
  status("shotStatus", `已保存草稿 ${saved.path}`);
});
action("exportShotbook", "shotStatus", () => downloadJSON("SHOTBOOK.json", readyShotbook()));
action("exportBundle", "handoffStatus", () => {
  const data = readyShotbook();
  const style = styles.get(data.style_id);
  if (!style?.content.trim()) throw Error("请先在风格库选定或导入此分镜使用的风格。");
  downloadJSON("knowledge-video-handoff.json", {
    schema_version: 1, style: { style_id: style.style_id, content: style.content }, shotbook: data
  });
});
byId("importFile").onchange = async event => {
  const file = event.target.files[0];
  if (!file) return;
  try {
    const data = JSON.parse(await file.text());
    if (object(data) && "schema_version" in data) {
      const style = data.style;
      if (data.schema_version !== 1 || !object(style) || typeof style.style_id !== "string" ||
          !styleIdPattern.test(style.style_id) || typeof style.content !== "string" ||
          !style.content.trim() || style.style_id !== data.shotbook?.style_id) {
        throw Error("交接包版本或风格 ID 不匹配，或缺少风格全文。");
      }
      loadShotbook(data.shotbook);
      putStyle(style.style_id, style.content);
    } else {
      loadShotbook(data);
      if (styles.has(shotbook.style_id)) selectStyle(shotbook.style_id);
    }
    status("handoffStatus", `已导入 ${shotbook.shots.length} 个镜头，可在分镜编排中继续编辑。`);
  } catch (error) {
    status("handoffStatus", error.message);
  } finally {
    event.target.value = "";
  }
};

function editDistance(source, target) {
  let row = Array.from({ length: target.length + 1 }, (_, index) => index);
  for (const [index, character] of source.entries()) {
    const next = [index + 1];
    for (const [column, other] of target.entries()) {
      next.push(Math.min(row[column + 1] + 1, next[column] + 1, row[column] + (character !== other)));
    }
    row = next;
  }
  return row[target.length];
}

action("compare", "diffResult", () => {
  const normalize = id => Array.from(value(id).toLowerCase().replace(/[^\p{L}\p{N}]/gu, ""));
  const truth = normalize("truth");
  const hypothesis = normalize("hypothesis");
  if (!truth.length || !hypothesis.length) throw Error("请输入口播稿原文和识别文本。");
  const errors = editDistance(truth, hypothesis);
  status("diffResult", `字符错误率 ${(errors / truth.length * 100).toFixed(2)}% · ${errors} 处编辑 / 原稿 ${truth.length} 字`);
});
action("verify", "verifyResult", async () => {
  status("verifyResult", "正在检查成片…");
  const result = await request("/api/verify", { mp4_path: value("mp4").trim() });
  status("verifyResult", JSON.stringify(result, null, 2));
});
action("commit", "commitStatus", async () => {
  const result = await request("/api/git-sync", { message: value("commitMessage") });
  status("commitStatus", result.message);
});

init();
