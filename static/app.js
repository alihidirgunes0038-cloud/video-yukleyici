const pick = document.querySelector("#file");
const drop = document.querySelector("#drop");
const title = document.querySelector("#name");
const details = document.querySelector("#details");
const choose = document.querySelector("#choose");
const statusLine = document.querySelector("#status");
const submit = document.querySelector("form button");
const progress = document.querySelector("form progress");
const initialTitle = title.textContent;
const initialDetails = details.textContent;
let video;

function message(text, error = false) {
  statusLine.textContent = text;
  statusLine.classList.toggle("error", error);
}

function select(file) {
  if (pick.disabled) return;
  pick.value = "";
  video = null;
  submit.hidden = true;
  title.textContent = initialTitle;
  details.textContent = initialDetails;
  choose.textContent = "Dosya seç";
  message("");
  if (!file) return;
  if (!/\.(mp4|webm|mov)$/i.test(file.name))
    return message("MP4, WebM veya MOV seç.", true);
  if (!file.size) return message("Dosya boş.", true);
  if (file.size > 500 * 1024 ** 2)
    return message("Dosya 500 MiB sınırını aşıyor.", true);
  video = file;
  title.textContent = file.name;
  details.textContent = file.size.toLocaleString("tr-TR") + " bayt";
  choose.textContent = "Dosyayı değiştir";
  submit.hidden = false;
}

pick.onchange = () => select(pick.files[0]);
drop.ondragover = (event) => {
  event.preventDefault();
  if (!pick.disabled) drop.classList.add("over");
};
drop.ondragleave = () => drop.classList.remove("over");
drop.ondrop = (event) => {
  event.preventDefault();
  drop.classList.remove("over");
  const files = event.dataTransfer.files;
  if (files.length !== 1) {
    select(null);
    return message("Tek seferde bir video seç.", true);
  }
  select(files[0]);
};

document.querySelector("form").onsubmit = (event) => {
  event.preventDefault();
  if (!video || pick.disabled) return;
  pick.disabled = submit.disabled = true;
  progress.hidden = false;
  progress.value = 0;
  message("Yükleniyor…");
  const request = new XMLHttpRequest();
  request.open("POST", "/upload");
  request.responseType = "json";
  request.setRequestHeader("X-Filename", encodeURIComponent(video.name));
  request.upload.onprogress = (event) => {
    if (event.lengthComputable)
      progress.value = (event.loaded * 100) / event.total;
  };
  request.onloadend = () => {
    pick.disabled = submit.disabled = false;
    progress.hidden = true;
    const ok = request.status === 201;
    if (ok) select(null);
    message(
      request.response?.message ||
        "Sunucuya ulaşılamadı. Uygulamanın açık olduğunu kontrol et.",
      !ok,
    );
  };
  request.send(video);
};

const el = (id) => document.getElementById(id);
const platforms = el("sites").textContent;
let domains = {};
let busy = false;
function tab(local) {
  el("upload").hidden = !local;
  el("panel").hidden = local;
  el("online").setAttribute("aria-pressed", !local);
  el("local").setAttribute("aria-pressed", local);
}
el("online").onclick = () => tab(false);
el("local").onclick = () => tab(true);

function detect() {
  const text = el("url").value.trim();
  let site;
  try {
    const link = new URL(text);
    if (
      link.protocol === "https:" &&
      !link.username &&
      link.pathname.length > 1
    )
      site = Object.keys(domains).find((k) =>
        domains[k].some(
          (d) => link.hostname === d || link.hostname.endsWith("." + d),
        ),
      );
  } catch {}
  el("sites").textContent = !text
    ? platforms
    : site
      ? site + " bağlantısı algılandı"
      : "Desteklenen bir video bağlantısı gir.";
  return site;
}
el("url").oninput = detect;
el("url").onkeydown = (e) => {
  if (e.key === "Enter") el("download").click();
};
el("paste").onclick = async () => {
  try {
    const text = await navigator.clipboard.readText();
    el("url").value = text.match(/https:\/\/[^\s]+/i)?.[0] || text;
    detect();
  } catch {
    el("url").focus();
    el("sites").textContent = "Bağlantıyı giriş alanına yapıştır.";
  }
};
async function post(path, body) {
  const res = await fetch(path, {
    method: "POST",
    body: body && JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.message);
  return data;
}
async function refresh() {
  try {
    const state = await post("/status");
    domains = state.sites;
    el("path").textContent = state.folder;
    busy = state.phase === "busy";
    const bar = el("transfer");
    bar.hidden = !busy;
    if (state.percent == null) bar.removeAttribute("value");
    else bar.value = state.percent;
    const last = [
      state.title,
      state.message,
      busy && state.percent != null && "%" + state.percent,
      busy && state.speed && state.speed + " MiB/sn",
    ]
      .filter(Boolean)
      .join(" · ");
    el("result").textContent = last;
    if (busy) setTimeout(refresh, 650);
  } catch {
    busy = false;
    el("result").textContent = "Yerel sunucuya erişilemiyor. Sayfayı yenile.";
  }
  el("download").disabled = busy;
}
el("download").onclick = async () => {
  if (!detect()) return el("url").focus();
  el("download").disabled = true;
  try {
    await post("/download", {
      url: el("url").value.trim(),
      level: Number(el("quality").value),
    });
    await refresh();
  } catch (error) {
    el("result").textContent = error.message;
    el("download").disabled = false;
  }
};
refresh();
