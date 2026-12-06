const updated = document.querySelector(".release-updated");
const status = document.querySelector(".release-status");
const list = document.querySelector(".release-list");
const releaseDate = new Intl.DateTimeFormat("en", { dateStyle: "long", timeZone: "UTC" });
const updateMonth = new Intl.DateTimeFormat("en", { month: "long", year: "numeric", timeZone: "UTC" });

function isText(value) {
  return typeof value === "string" && value.trim().length > 0;
}

function parseDate(value) {
  if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(value)) {
    throw new Error("Invalid release date");
  }
  const date = new Date(value);
  if (!Number.isFinite(date.getTime()) || date.toISOString().slice(0, 10) !== value) {
    throw new Error("Invalid release date");
  }
  return date;
}

function readReleases(feed) {
  if (feed?.schemaVersion !== 1 || !Array.isArray(feed.releases)) {
    throw new Error("Unsupported release feed");
  }

  return feed.releases.map((release) => {
    if (!isText(release?.version) || !Array.isArray(release.sections) || !release.sections.length) {
      throw new Error("Invalid release");
    }

    for (const section of release.sections) {
      if (!isText(section?.title) || !Array.isArray(section.items) ||
          !section.items.length || !section.items.every(isText)) {
        throw new Error("Invalid release section");
      }
    }

    return { ...release, publishedAt: parseDate(release.date) };
  }).sort((first, second) => second.publishedAt - first.publishedAt);
}

function createTextElement(tag, content) {
  const element = document.createElement(tag);
  element.textContent = content;
  return element;
}

function renderRelease(release) {
  const article = document.createElement("article");
  article.className = "release";

  const header = document.createElement("header");
  const date = createTextElement("time", releaseDate.format(release.publishedAt));
  date.className = "release-date";
  date.dateTime = release.date;
  header.append(createTextElement("h2", release.version), date);

  const notes = document.createElement("div");
  for (const group of release.sections) {
    const section = document.createElement("section");
    const items = document.createElement("ul");
    for (const item of group.items) {
      items.append(createTextElement("li", item));
    }
    section.append(createTextElement("h3", group.title), items);
    notes.append(section);
  }

  article.append(header, notes);
  return article;
}

async function loadReleases() {
  status.textContent = "Loading release notes…";
  try {
    const response = await fetch("../release.json");
    if (!response.ok) {
      throw new Error("Release feed request failed");
    }

    const releases = readReleases(await response.json());
    if (!releases.length) {
      status.textContent = "No release notes yet.";
      return;
    }

    list.append(...releases.map(renderRelease));
    updated.textContent = `Updated ${updateMonth.format(releases[0].publishedAt)}`;
    status.textContent = "";
  } catch {
    status.textContent = "Release notes couldn’t load. Please refresh to try again.";
  }
}

loadReleases();
