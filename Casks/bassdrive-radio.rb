cask "bassdrive-radio" do
  version "0.8.9,23"
  sha256 "5156b28cb13c5526b0cf2490713eddc0b1317a371844889d8712e1d867868a3b"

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
