# Customize the Appearance

How to add project-specific styling and scripting to the docs site.

## Where the files live

- `docs/stylesheets/extra.css` for styles. Empty by default; nothing there changes the theme.
- `docs/stylesheets/extra.js` for scripts. Empty by default.

Both are already loaded by Zensical through `extra_css` and `extra_javascript` in `zensical.toml`. Paths in those lists are relative to `docs/`.

To add another stylesheet, append it to the list:

```toml
extra_css = ["stylesheets/extra.css", "stylesheets/more.css"]
```

## Custom colours

Two steps:

1. In `zensical.toml`, signal that you define your own values:

   ```toml
   [project.theme.palette]
   primary = "custom"
   accent = "custom"
   ```

2. In `docs/stylesheets/extra.css`, define the variables per scheme:

   ```css
   [data-md-color-scheme="default"] {
     --md-primary-fg-color: <value>;
   }
   [data-md-color-scheme="slate"] {
     --md-default-bg-color: <value>;
   }
   ```

Setting `primary` or `accent` to `"custom"` without defining the variables leaves those parts unstyled, so do both steps together.

To force one scheme instead of offering a toggle, set `scheme = "slate"` or `scheme = "default"` in `[project.theme.palette]`. A fixed scheme means there is nothing to switch between, so no colour toggle is shown.

## Preview

Run `uvx zensical serve` and check the result before committing.
