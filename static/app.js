const pick = document.querySelector("#file");
const drop = document.querySelector("#drop");
const title = document.querySelector("#name");
const details = document.querySelector("#details");
const choose = document.querySelector("#choose");
const statusLine = document.querySelector("#status");
const submit = document.querySelector("button");
const progress = document.querySelector("progress");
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
  if (!/\.(mp4|webm|mov)$/i.test(file.name)) return message("MP4, WebM veya MOV seç.", true);
  if (!file.size) return message("Dosya boş.", true);
  if (file.size > 500 * 1024 ** 2) return message("Dosya 500 MiB sınırını aşıyor.", true);
  video = file;
  title.textContent = file.name;
  details.textContent = file.size.toLocaleString("tr-TR") + " bayt";
  choose.textContent = "Dosyayı değiştir";
  submit.hidden = false;
}

pick.onchange = () => select(pick.files[0]);
drop.ondragover = event => {
  event.preventDefault();
  if (!pick.disabled) drop.classList.add("over");
};
drop.ondragleave = () => drop.classList.remove("over");
drop.ondrop = event => {
  event.preventDefault();
  drop.classList.remove("over");
  const files = event.dataTransfer.files;
  if (files.length !== 1) {
    select(null);
    return message("Tek seferde bir video seç.", true);
  }
  select(files[0]);
};

document.querySelector("form").onsubmit = event => {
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
  request.upload.onprogress = event => {
    if (event.lengthComputable) progress.value = event.loaded * 100 / event.total;
  };
  request.onloadend = () => {
    pick.disabled = submit.disabled = false;
    progress.hidden = true;
    const ok = request.status === 201;
    if (ok) select(null);
    message(request.response?.message || "Sunucuya ulaşılamadı. Uygulamanın açık olduğunu kontrol et.", !ok);
  };
  request.send(video);
};
