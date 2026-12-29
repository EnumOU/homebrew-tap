cask "bassdrive-radio" do
  version "0.8.14,29"
  sha256 "d75b6b850bad192c0953712dfd1290f872df8faf2c8d175380c5dc600fa08797"

  url "https://github.com/EnumOU/bassdrive-app/releases/download/v#{version.csv.first}/Bassdrive-Radio-macOS.dmg"
  name "Bassdrive Radio"
  desc "Stream Bassdrive 24/7 Drum & Bass radio and archived shows"
  homepage "https://github.com/EnumOU/bassdrive-app"

  livecheck do
    url :url
    strategy :github_latest
  end

  auto_updates true

  app "Bassdrive Radio.app"

  zap trash: [
    "~/Library/Application Support/ee.enum.bassdrive",
    "~/Library/Caches/ee.enum.bassdrive",
    "~/Library/Containers/ee.enum.bassdrive",
    "~/Library/Preferences/ee.enum.bassdrive.plist",
  ]
end
