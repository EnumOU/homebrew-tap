cask "toccata" do
  version "0.1.1,15"
  sha256 "2b445e627112efcba91bac548890d944d81a43ede01ab21e5b2388f2e59af509"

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
