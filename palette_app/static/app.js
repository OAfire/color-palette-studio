const DEFAULT_COLORS = ["#E1B382", "#D37A63", "#6C7D67", "#395C6B", "#F2E6D0"];

const state = {
  colors: [...DEFAULT_COLORS],
  locked: new Set(),
  palettes: [],
};

const swatches = document.querySelector("#swatches");
const paletteList = document.querySelector("#saved-palettes");
const status = document.querySelector("#status");
const nameInput = document.querySelector("#palette-name");

async function api(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: {
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...options.headers,
    },
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.error || `HTTP ${response.status}`);
  }
  return response.status === 204 ? null : response.json();
}

function announce(message, isError = false) {
  status.textContent = message;
  status.classList.toggle("error", isError);
}

function renderSwatches() {
  swatches.replaceChildren();
  state.colors.forEach((color, position) => {
    const card = document.createElement("article");
    card.className = "swatch";
    card.style.setProperty("--swatch-color", color);

    const preview = document.createElement("div");
    preview.className = "swatch-color";
    preview.setAttribute("aria-label", `Цвет ${color}`);

    const footer = document.createElement("div");
    footer.className = "swatch-footer";
    const code = document.createElement("span");
    code.className = "color-code";
    code.textContent = color;

    const lock = document.createElement("button");
    const locked = state.locked.has(position);
    lock.className = `lock-button${locked ? " is-locked" : ""}`;
    lock.type = "button";
    lock.textContent = locked ? "●" : "○";
    lock.setAttribute("aria-pressed", String(locked));
    lock.setAttribute(
      "aria-label",
      `${locked ? "Открепить" : "Закрепить"} цвет ${color}`,
    );
    lock.addEventListener("click", () => {
      if (state.locked.has(position)) state.locked.delete(position);
      else state.locked.add(position);
      renderSwatches();
    });

    footer.append(code, lock);
    card.append(preview, footer);
    swatches.append(card);
  });
}

function renderLibrary() {
  paletteList.replaceChildren();
  document.querySelector("#saved-count").textContent = state.palettes.length;
  document.querySelector("#empty-state").hidden = state.palettes.length > 0;

  for (const palette of state.palettes) {
    const card = document.createElement("article");
    card.className = "saved-card";
    const colors = document.createElement("div");
    colors.className = "saved-colors";
    palette.colors.forEach(({ hex }) => {
      const chip = document.createElement("span");
      chip.style.backgroundColor = hex;
      chip.setAttribute("aria-label", hex);
      colors.append(chip);
    });

    const details = document.createElement("div");
    details.className = "saved-details";
    const title = document.createElement("strong");
    title.textContent = palette.name;
    const metadata = document.createElement("span");
    metadata.textContent = `${palette.colors.length} оттенков`;
    details.append(title, metadata);

    const actions = document.createElement("div");
    actions.className = "saved-actions";
    const load = document.createElement("button");
    load.type = "button";
    load.textContent = "Открыть";
    load.setAttribute("aria-label", `Открыть палитру ${palette.name}`);
    load.addEventListener("click", () => loadPalette(palette.id));
    const remove = document.createElement("button");
    remove.type = "button";
    remove.textContent = "Удалить";
    remove.setAttribute("aria-label", `Удалить палитру ${palette.name}`);
    remove.addEventListener("click", () => deletePalette(palette.id));
    actions.append(load, remove);

    card.append(colors, details, actions);
    paletteList.append(card);
  }
}

async function refreshPalettes() {
  state.palettes = await api("/api/palettes");
  renderLibrary();
}

async function loadPalette(id) {
  try {
    const palette = await api(`/api/palettes/${id}`);
    state.colors = palette.colors.map(({ hex }) => hex);
    state.locked = new Set(
      palette.colors.filter(({ locked }) => locked).map(({ position }) => position),
    );
    nameInput.value = palette.name;
    renderSwatches();
    announce(`Открыта палитра «${palette.name}»`);
  } catch (error) {
    announce(`Не удалось открыть палитру: ${error.message}`, true);
  }
}

async function randomize() {
  const palette = await api("/api/randomize", {
    method: "POST",
    body: JSON.stringify({
      colors: state.colors,
      locked: [...state.locked],
    }),
  });
  state.colors = palette.colors;
  renderSwatches();
  announce("Новая палитра готова. Закреплённые цвета сохранены.");
}

async function savePalette() {
  const name = nameInput.value.trim() || `Палитра ${new Date().toLocaleDateString("ru-RU")}`;
  const palette = await api("/api/palettes", {
    method: "POST",
    body: JSON.stringify({
      name,
      colors: state.colors,
      locked: [...state.locked],
    }),
  });
  nameInput.value = palette.name;
  await refreshPalettes();
  announce(`Палитра «${palette.name}» сохранена`);
}

async function deletePalette(id) {
  try {
    await api(`/api/palettes/${id}`, { method: "DELETE" });
    await refreshPalettes();
    announce("Палитра удалена");
  } catch (error) {
    announce(`Не удалось удалить палитру: ${error.message}`, true);
  }
}

document.querySelector("#randomize").addEventListener("click", async () => {
  try {
    await randomize();
  } catch (error) {
    announce(`Не удалось создать палитру: ${error.message}`, true);
  }
});

document.querySelector("#save").addEventListener("click", async () => {
  try {
    await savePalette();
  } catch (error) {
    announce(`Не удалось сохранить палитру: ${error.message}`, true);
  }
});

async function start() {
  renderSwatches();
  try {
    await refreshPalettes();
  } catch (error) {
    announce(`Не удалось загрузить сохранённые палитры: ${error.message}`, true);
  }
}

start();
