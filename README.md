# Tenfold release feed

`release.json` is the public feed for the iPhone app and the website’s `/release-notes/` page. Keep the file at the site root and preserve `schemaVersion: 1` for compatible updates.

Add published versions to the `releases` array using this structure. The date is the release date in `YYYY-MM-DD` format. Use one or more sections, with one or more plain-text items per section. The website displays newer dates first and keeps the section and item order from the feed.

```json
{
  "schemaVersion": 1,
  "releases": [
    {
      "version": "1.0.0",
      "date": "2026-12-06",
      "sections": [
        {
          "title": "New features",
          "items": ["Swipe to change the conversion scale."]
        }
      ]
    }
  ]
}
```

An empty `releases` array is valid before the first public release.
