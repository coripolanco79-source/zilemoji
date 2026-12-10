const PAGE_SIZE = 72;
const VECTOR_ASSETS = {
  "1f600": "grinning-face.svg",
  "1f602": "laughing-face.svg",
  "1f622": "crying-face.svg",
  "1f60d": "heart-eyes.svg",
  "1f60e": "sunglasses-face.svg",
  "1f973": "party-face.svg",
  "2764-fe0f": "red-heart.svg",
  "1f431": "cat-face.svg",
  "1f525": "fire.svg",
  "1f44d": "thumbs-up.svg",
};

const state = {
  emojis: [],
  category: "All",
  query: "",
  favoritesOnly: false,
  visibleCount: PAGE_SIZE,
  favorites: new Set(JSON.parse(localStorage.getItem("zilemoji-favorites") || "[]")),
};

const grid = document.querySelector("#emoji-grid");
const search = document.querySelector("#search");
const categoryFilters = document.querySelector("#category-filters");
const resultsLabel = document.querySelector("#results-label");
const loadMoreButton = document.querySelector("#load-more");
const favoriteCount = document.querySelector("#favorite-count");
const favoritesToggle = document.querySelector("#favorites-toggle");
const toast = document.querySelector("#toast");
let toastTimer;

function codepointKey(entry) {
  return entry.codepoints.map((point) => point.toLowerCase()).join("-");
}

function getVector(entry) {
  return VECTOR_ASSETS[codepointKey(entry)] || null;
}

function getFilteredEmojis() {
  const query = state.query.trim().toLocaleLowerCase();
  return state.emojis.filter((entry) => {
    const matchesCategory = state.category === "All" || entry.category === state.category;
    const matchesFavorite = !state.favoritesOnly || state.favorites.has(entry.id);
    const matchesQuery = !query || `${entry.name} ${entry.category} ${entry.subgroup}`.toLocaleLowerCase().includes(query);
    return matchesCategory && matchesFavorite && matchesQuery;
  });
}

function renderCategories() {
  const counts = new Map();
  for (const entry of state.emojis) counts.set(entry.category, (counts.get(entry.category) || 0) + 1);
  const categories = ["All", ...counts.keys()];
  categoryFilters.replaceChildren(...categories.map((category) => {
    const button = document.createElement("button");
    button.className = "category-chip";
    button.type = "button";
    button.textContent = category === "All" ? `All ${state.emojis.length.toLocaleString()}` : `${category} ${counts.get(category)}`;
    button.setAttribute("aria-pressed", String(state.category === category));
    button.addEventListener("click", () => {
      state.category = category;
      state.visibleCount = PAGE_SIZE;
      render();
    });
    return button;
  }));
}

function showToast(message) {
  window.clearTimeout(toastTimer);
  toast.textContent = message;
  toast.classList.add("is-visible");
  toastTimer = window.setTimeout(() => toast.classList.remove("is-visible"), 2300);
}

async function copyEmoji(entry) {
  try {
    await navigator.clipboard.writeText(entry.emoji);
    showToast(`${entry.emoji} copied to your clipboard`);
  } catch {
    showToast("Clipboard access was blocked. You can select and copy the emoji directly.");
  }
}

function toggleFavorite(entry) {
  if (state.favorites.has(entry.id)) state.favorites.delete(entry.id);
  else state.favorites.add(entry.id);
  localStorage.setItem("zilemoji-favorites", JSON.stringify([...state.favorites]));
  render();
}

function createCard(entry) {
  const card = document.createElement("article");
  card.className = "emoji-card";
  const vector = getVector(entry);
  if (vector) {
    const badge = document.createElement("span");
    badge.className = "vector-badge";
    badge.title = "Original SVG vector";
    badge.setAttribute("aria-label", "Original SVG vector");
    card.append(badge);
  }

  const actions = document.createElement("div");
  actions.className = "card-actions";
  const copyButton = document.createElement("button");
  copyButton.className = "card-action";
  copyButton.type = "button";
  copyButton.title = `Copy ${entry.name}`;
  copyButton.setAttribute("aria-label", `Copy ${entry.name}`);
  copyButton.textContent = "⧉";
  copyButton.addEventListener("click", () => copyEmoji(entry));
  actions.append(copyButton);

  if (vector) {
    const downloadLink = document.createElement("a");
    downloadLink.className = "card-action";
    downloadLink.href = `./public/vectors/${vector}`;
    downloadLink.download = vector;
    downloadLink.title = `Download ${entry.name} SVG`;
    downloadLink.setAttribute("aria-label", `Download ${entry.name} SVG`);
    downloadLink.textContent = "↓";
    actions.append(downloadLink);
  }

  const favoriteButton = document.createElement("button");
  favoriteButton.className = `card-action${state.favorites.has(entry.id) ? " is-favorite" : ""}`;
  favoriteButton.type = "button";
  favoriteButton.title = state.favorites.has(entry.id) ? "Remove from favorites" : "Add to favorites";
  favoriteButton.setAttribute("aria-label", favoriteButton.title);
  favoriteButton.setAttribute("aria-pressed", String(state.favorites.has(entry.id)));
  favoriteButton.textContent = state.favorites.has(entry.id) ? "♥" : "♡";
  favoriteButton.addEventListener("click", () => toggleFavorite(entry));
  actions.append(favoriteButton);
  card.append(actions);

  const icon = document.createElement("div");
  icon.className = "emoji-card-icon";
  if (vector) {
    const image = document.createElement("img");
    image.src = `./public/vectors/${vector}`;
    image.alt = "";
    image.loading = "lazy";
    icon.append(image);
  } else {
    const glyph = document.createElement("span");
    glyph.className = "emoji-glyph";
    glyph.textContent = entry.emoji;
    glyph.setAttribute("aria-hidden", "true");
    icon.append(glyph);
  }
  card.append(icon);

  const name = document.createElement("div");
  name.className = "emoji-card-name";
  name.textContent = entry.name;
  name.title = entry.name;
  const category = document.createElement("div");
  category.className = "emoji-card-category";
  category.textContent = entry.category;
  card.append(name, category);
  return card;
}

function render() {
  renderCategories();
  const matches = getFilteredEmojis();
  const visible = matches.slice(0, state.visibleCount);
  grid.replaceChildren(...visible.map(createCard));
  const shown = visible.length.toLocaleString();
  const total = matches.length.toLocaleString();
  resultsLabel.textContent = state.favoritesOnly
    ? `Showing ${shown} of ${total} saved emoji${matches.length === 1 ? "" : "s"}`
    : `Showing ${shown} of ${total} emoji${matches.length === 1 ? "" : "s"}`;
  loadMoreButton.disabled = visible.length >= matches.length;
  loadMoreButton.textContent = `Show ${Math.min(PAGE_SIZE, matches.length - visible.length)} more ↓`;
  favoriteCount.textContent = state.favorites.size.toLocaleString();
  favoritesToggle.setAttribute("aria-pressed", String(state.favoritesOnly));
  if (matches.length === 0) {
    const empty = document.createElement("div");
    empty.className = "empty-state";
    const headline = document.createElement("strong");
    headline.textContent = state.favoritesOnly ? "No favorites just yet." : "No emoji found.";
    const message = document.createElement("span");
    message.textContent = state.favoritesOnly ? "Tap the heart on an emoji to save it here." : "Try another search or choose a different category.";
    empty.append(headline, message);
    grid.append(empty);
  }
}

async function start() {
  const response = await fetch("./data/emojis.json");
  if (!response.ok) throw new Error(`Could not load emoji data: ${response.status}`);
  state.emojis = await response.json();
  document.querySelector("#total-count").textContent = state.emojis.length.toLocaleString();
  document.querySelector("#year").textContent = new Date().getFullYear();
  render();
}

search.addEventListener("input", () => {
  state.query = search.value;
  state.visibleCount = PAGE_SIZE;
  render();
});

loadMoreButton.addEventListener("click", () => {
  state.visibleCount += PAGE_SIZE;
  render();
});

favoritesToggle.addEventListener("click", () => {
  state.favoritesOnly = !state.favoritesOnly;
  state.visibleCount = PAGE_SIZE;
  render();
});

document.addEventListener("keydown", (event) => {
  if (event.key === "/" && !["INPUT", "TEXTAREA"].includes(document.activeElement.tagName)) {
    event.preventDefault();
    search.focus();
  }
  if (event.key === "Escape" && document.activeElement === search) {
    search.value = "";
    state.query = "";
    state.visibleCount = PAGE_SIZE;
    render();
  }
});

start().catch((error) => {
  console.error(error);
  resultsLabel.textContent = "The emoji collection could not be loaded.";
  grid.innerHTML = '<div class="empty-state"><strong>Something went wrong.</strong><span>Reload the page to try again.</span></div>';
});
