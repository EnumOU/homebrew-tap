# Enum Homebrew tap

Install [Bassdrive Radio](https://github.com/EnumOU/bassdrive-app) on macOS 12 or later.

```sh
brew install --cask enumou/tap/bassdrive-radio
```

If you installed Bassdrive from the previous tap, quit the app and switch taps with the following commands. Leave out `--zap` to keep your settings and downloads.

```sh
brew uninstall --cask v3rm0n/tap/bassdrive-radio
brew install --cask enumou/tap/bassdrive-radio
```

Bassdrive checks for updates automatically. To upgrade through Homebrew, run

```sh
brew update
brew upgrade --cask --greedy enumou/tap/bassdrive-radio
```
