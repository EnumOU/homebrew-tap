# Enum Homebrew tap

Run `brew tap enumou/tap` to add the tap. If Homebrew asks for trust, review the cask linked below and run `brew trust --cask enumou/tap/bassdrive-radio` or `brew trust --cask enumou/tap/toccata` for the app you want.

| App | Requires | Install |
| --- | --- | --- |
| [Bassdrive Radio](Casks/bassdrive-radio.rb) | macOS 12 or later | `brew install --cask enumou/tap/bassdrive-radio` |
| [Toccata](Casks/toccata.rb) | macOS 26 or later | `brew install --cask enumou/tap/toccata` |

Both apps use Sparkle. To upgrade manually through Homebrew, run `brew update` followed by `brew upgrade --cask --greedy` with the full cask name.

## Moving Bassdrive from v3rm0n/tap

Homebrew can move the existing installation receipt during `brew update` if it trusts the destination. To prepare before updating, run these commands after reviewing the Bassdrive cask.

```sh
brew tap enumou/tap
brew trust --cask enumou/tap/bassdrive-radio
brew update
```

If Homebrew already skipped the migration, quit Bassdrive and run `brew reinstall --cask enumou/tap/bassdrive-radio` after the steps above. You can keep the old tap for its other packages.
