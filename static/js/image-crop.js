// Crop editor for the CMS. Opens from any "Crop" button beside a chosen image, or from the
// image's own page. Dragging, zooming and resizing are done by Cropper.js; the server cuts
// the saved area with Wagtail, and the uploaded file is never changed.
(() => {
  if (window.vgsdcCropEditor) return; // The file can be included by several form fields.
  window.vgsdcCropEditor = true;

  const MAX_ZOOM = 5;
  let dialog;
  let cropper = null;
  let info = null; // What the server knows about this image.
  let current = null; // The placement being edited.
  let shape = "";
  let changed = false;
  let automatic = false; // True after Reset, until the area is moved again.
  let fitted = 1; // Zoom at which the whole picture fits.
  let settling = false; // True while the script itself moves the area.
  let opener = null;
  let address = "";

  const find = (name) => dialog.querySelector(`[data-crop="${name}"]`);

  function build() {
    dialog = document.createElement("dialog");
    dialog.className = "crop-dialog";
    dialog.setAttribute("aria-labelledby", "crop-title");
    // Fixed text only. Titles and labels from the server are added with textContent.
    dialog.innerHTML = `
      <div class="crop-head"><h2 id="crop-title">Crop image</h2><p data-crop="name"></p></div>
      <div class="crop-choices">
        <label data-crop="placement-box">Where it is shown <select data-crop="placement"></select></label>
        <label data-crop="shape-box">Shape <select data-crop="shape"></select></label>
      </div>
      <div class="crop-main">
        <div>
          <div class="crop-stage" data-crop="stage" tabindex="0" role="application"
            aria-label="Crop area. Arrow keys move it, plus and minus zoom."><img data-crop="image" alt=""></div>
          <div class="crop-zoom">
            <button type="button" class="button button-small button-secondary" data-crop="out" aria-label="Zoom out">−</button>
            <input type="range" min="0" max="100" value="0" step="1" data-crop="zoom" aria-label="Zoom">
            <button type="button" class="button button-small button-secondary" data-crop="in" aria-label="Zoom in">+</button>
          </div>
          <p class="crop-help">Drag the picture or the frame to reposition. Drag the corners to change the area.</p>
        </div>
        <div class="crop-side"><h3>On the website</h3><div class="crop-frame" data-crop="frame"></div>
          <p data-crop="size"></p><p class="crop-warning" data-crop="warning" hidden>This area is small and may look blurred on large screens.</p></div>
      </div>
      <p class="crop-status" data-crop="status" role="status"></p>
      <div class="crop-actions">
        <button type="button" class="button" data-crop="save">Save crop</button>
        <button type="button" class="button button-secondary" data-crop="reset">Reset to automatic</button>
        <button type="button" class="button button-secondary" data-crop="cancel">Cancel</button>
      </div>`;
    document.body.append(dialog);

    find("placement").addEventListener("change", (event) => {
      if (!mayDiscard()) {
        event.target.value = current.key;
        return;
      }
      choose(event.target.value);
    });
    find("shape").addEventListener("change", (event) => {
      shape = event.target.value;
      start(current.automatic[shape]);
      touch();
    });
    find("zoom").addEventListener("input", (event) => zoomTo(fitted * MAX_ZOOM ** (event.target.value / 100)));
    find("in").addEventListener("click", () => zoomBy(1.15));
    find("out").addEventListener("click", () => zoomBy(1 / 1.15));
    find("stage").addEventListener("keydown", onKey);
    find("save").addEventListener("click", save);
    find("reset").addEventListener("click", reset);
    find("cancel").addEventListener("click", close);
    dialog.addEventListener("cancel", (event) => {
      event.preventDefault(); // Escape asks first, like the Cancel button.
      close();
    });
    dialog.addEventListener("close", () => {
      cropper?.destroy();
      cropper = null;
      opener?.focus();
    });
  }

  const mayDiscard = () => !changed || window.confirm("Discard the changes to this crop?");
  const say = (text, problem = false) => {
    find("status").textContent = text;
    find("status").classList.toggle("is-problem", problem);
  };

  function close() {
    if (mayDiscard()) dialog.close();
  }

  function touch() {
    if (settling) return;
    changed = true;
    automatic = false;
    say("");
    find("cancel").textContent = "Cancel";
  }

  async function open(button) {
    if (!dialog) build();
    opener = button;
    const chooser = button.closest(".chooser");
    const id = chooser && document.getElementById(chooser.id.replace(/-chooser$/, ""))?.value;
    address = chooser ? button.dataset.cropUrl.replace(/\/0\/$/, `/${id}/`) : button.dataset.cropUrl;
    if (chooser && !id) return;
    changed = false;
    info = null;
    find("name").textContent = "";
    find("save").disabled = true;
    find("reset").disabled = true;
    find("placement-box").hidden = true;
    find("shape-box").hidden = true;
    find("cancel").textContent = "Cancel";
    say("Loading…");
    dialog.showModal();
    try {
      const response = await fetch(address, { headers: { Accept: "application/json" } });
      if (response.status === 403) throw new Error("You do not have permission to change this image.");
      if (!response.ok || !response.headers.get("Content-Type")?.includes("json")) {
        throw new Error("The image could not be loaded. Reload the page and try again.");
      }
      info = await response.json();
    } catch (error) {
      say(error.message, true);
      return;
    }
    const wanted = button.dataset.cropPlacements?.split(" ").filter(Boolean) ?? [];
    if (wanted.length) info.placements = info.placements.filter(({ key }) => wanted.includes(key));
    find("name").textContent = info.title;
    listPlacements();
    find("placement-box").hidden = info.placements.length < 2;
    choose((info.placements.find((item) => item.saved) ?? info.placements[0]).key);
  }

  function listPlacements() {
    const select = find("placement");
    const chosen = current?.key;
    select.replaceChildren(...info.placements.map(({ key, label, saved }) => new Option(saved ? `${label} (cropped)` : label, key)));
    if (info.placements.some(({ key }) => key === chosen)) select.value = chosen;
  }

  function choose(key) {
    current = info.placements.find((item) => item.key === key);
    find("placement").value = key;
    shape = current.saved?.shape || current.shapes[0] || "";
    find("shape-box").hidden = current.shapes.length < 2;
    const names = { "4:3": "Landscape (4:3)", "1:1": "Square (1:1)" };
    find("shape").replaceChildren(...current.shapes.map((item) => new Option(names[item] ?? item, item)));
    find("shape").value = shape;
    changed = false;
    automatic = false;
    say(current.saved ? "" : "This place uses the automatic crop at the moment.");
    start(current.saved?.area ?? current.automatic[shape]);
  }

  // (Re)starts Cropper with an area given in 100,000ths of the picture.
  function start(area) {
    cropper?.destroy();
    settling = true;
    find("save").disabled = true;
    const image = find("image");
    const [across, down] = shape ? shape.split(":").map(Number) : [];
    const preview = document.createElement("div");
    preview.className = "crop-preview";
    preview.style.height = `${shape ? (240 * down) / across : 240}px`;
    find("frame").replaceChildren(preview);
    find("frame").classList.toggle("is-round", current.circle);
    find("stage").classList.toggle("is-round", current.circle);
    image.src = info.url;
    cropper = new window.Cropper(image, {
      viewMode: 1,
      dragMode: "move",
      aspectRatio: shape ? across / down : NaN,
      autoCropArea: 1,
      toggleDragModeOnDblclick: false,
      wheelZoomRatio: 0.06,
      checkCrossOrigin: false,
      checkOrientation: false,
      minCropBoxWidth: 40,
      minCropBoxHeight: 40,
      preview,
      ready() {
        const { naturalWidth, width } = cropper.getCanvasData();
        fitted = width / naturalWidth;
        const { naturalWidth: w, naturalHeight: h } = cropper.getImageData();
        const [left, top, boxWidth, boxHeight] = area.map((value) => value / info.scale);
        cropper.setData({ x: left * w, y: top * h, width: boxWidth * w, height: boxHeight * h });
        settling = false;
        find("save").disabled = false;
        find("reset").disabled = false;
        showSize();
      },
      cropstart: touch,
      crop: showSize,
      zoom(event) {
        if (event.detail.ratio < fitted * 0.999 || event.detail.ratio > fitted * MAX_ZOOM * 1.001) {
          event.preventDefault();
          return;
        }
        find("zoom").value = (Math.log(event.detail.ratio / fitted) / Math.log(MAX_ZOOM)) * 100;
        touch();
      },
    });
  }

  function zoomTo(ratio) {
    if (cropper?.ready) cropper.zoomTo(Math.min(Math.max(ratio, fitted), fitted * MAX_ZOOM));
  }

  function zoomBy(factor) {
    if (!cropper?.ready) return;
    const { width, naturalWidth } = cropper.getCanvasData();
    zoomTo((width / naturalWidth) * factor);
  }

  function onKey(event) {
    const moves = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
    if (!cropper?.ready) return;
    if (moves[event.key]) {
      const step = event.shiftKey ? 10 : 2;
      const box = cropper.getCropBoxData();
      cropper.setCropBoxData({ left: box.left + moves[event.key][0] * step, top: box.top + moves[event.key][1] * step });
      touch();
    } else if (event.key === "+" || event.key === "=") zoomBy(1.15);
    else if (event.key === "-") zoomBy(1 / 1.15);
    else return;
    event.preventDefault();
  }

  function readArea() {
    const { x, y, width, height } = cropper.getData();
    const { naturalWidth, naturalHeight } = cropper.getImageData();
    const part = (value, whole) => Math.min(info.scale, Math.max(0, Math.round((value / whole) * info.scale)));
    return [part(x, naturalWidth), part(y, naturalHeight), part(width, naturalWidth), part(height, naturalHeight)];
  }

  function showSize() {
    if (!cropper?.ready || settling) return;
    const [, , width, height] = readArea();
    const pixels = Math.round((width / info.scale) * info.width);
    find("size").textContent = `${pixels} × ${Math.round((height / info.scale) * info.height)} pixels of the original`;
    find("warning").hidden = pixels >= current.recommended * 0.6;
  }

  function reset() {
    shape = current.shapes[0] || "";
    find("shape").value = shape;
    start(current.automatic[shape]);
    automatic = true;
    changed = Boolean(current.saved);
    say(changed ? "Automatic crop shown. Save to use it." : "This place uses the automatic crop at the moment.");
  }

  async function save() {
    const token = document.querySelector("[name=csrfmiddlewaretoken]")?.value;
    find("save").disabled = true;
    say("Saving…");
    try {
      const response = await fetch(address, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": token },
        body: JSON.stringify({ placement: current.key, shape, area: automatic ? null : readArea() }),
      });
      const answer = await response.json().catch(() => null);
      if (!response.ok || !answer) throw new Error(answer?.error ?? "The crop could not be saved. Please try again.");
      current.saved = answer.saved;
      changed = false;
      listPlacements();
      find("cancel").textContent = "Close";
      say(answer.saved ? "Saved. The website now shows this crop." : "Saved. The website now uses the automatic crop.");
    } catch (error) {
      say(error.message, true);
    } finally {
      find("save").disabled = false;
    }
  }

  document.addEventListener("click", (event) => {
    const button = event.target.closest("[data-crop-open]");
    if (button) open(button);
  });
})();
