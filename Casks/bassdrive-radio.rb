cask "bassdrive-radio" do
  version "0.8.10,24"
  sha256 "19a0f100461a1ae688752d7486496d8002574766cd027ae945dcb593deff05d1"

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
