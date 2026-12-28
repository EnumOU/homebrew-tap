cask "toccata" do
  version "0.1.1,14"
  sha256 "b5974f8ae8bcea0783c4e7d624195942ac61db82e05a2f60423a1d5f05a0f5d3"

  url "https://enum.ee/downloads/toccata/Toccata-#{version.csv.first}-#{version.csv.second}-macOS.dmg"
  name "Toccata"
  desc "Music player for Jellyfin and local files"
  homepage "https://enum.ee/apps.html#toccata"

  livecheck do
    url "https://enum.ee/downloads/toccata/appcast.xml"
    strategy :sparkle
  end

  auto_updates true
  depends_on macos: :tahoe

  app "Toccata.app"
end
