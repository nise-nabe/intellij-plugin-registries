# intellij-plugin-registries

Custom IntelliJ Platform plugin repository hosted with GitHub Pages.

Registry URL for IDE configuration:

```text
https://nise-nabe.github.io/intellij-plugin-registries/updatePlugins.xml
```

Add it in a JetBrains IDE under **Settings/Preferences → Plugins → ⚙ → Manage Plugin Repositories**.

## Current plugins

| Plugin | Version | Download |
|--------|---------|----------|
| Armeria (`com.linecorp.armeria`) | 0.5.2 | [GitHub Release asset](https://github.com/nise-nabe/armeria-intellij-plugin/releases/download/v0.5.2/armeria-intellij-plugin-0.5.2.zip) |
| TypeSpec Support (`com.example.typespec`) | 0.3.0 | [GitHub Release asset](https://github.com/nise-nabe/typespec-intellij-plugin/releases/download/v0.3.0/TypeSpecPlugin-0.3.0.zip) |

## Updating the registry

1. Edit `registry.json`.
2. Run `python3 scripts/generate.py`.
3. Run `python3 scripts/validate.py` and `python3 scripts/generate.py --check`.
4. Commit both `registry.json` and the generated `site/updatePlugins.xml`.

The download URL may point to any HTTPS URL. This registry currently points to GitHub Release assets instead of copying plugin ZIP files into the Pages site.

## Publishing

Pushes to `main` run `.github/workflows/pages.yml`, validate the registry, and deploy `site/` to GitHub Pages. The repository must have Pages configured with **GitHub Actions** as the source.
