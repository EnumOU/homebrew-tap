"""Refresh a cask from an authenticated, publicly available Sparkle release."""
import argparse
import base64
import hashlib
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

ROOT = Path(__file__).resolve().parents[2]
SP = "{http://www.andymatuschak.org/xml-namespaces/sparkle}"
RADIO = "https://github.com/EnumOU/bassdrive-app/releases"
TOCCATA = "https://enum.ee/downloads/toccata"
APPS = {
    "bassdrive-radio": (f"{RADIO}/latest/download/appcast.xml", "ee.enum.bassdrive",
                        "CrlNREhsyrWuYRp6Wga3lBeb+GcvPoT2B28I7dZk9zQ="),
    "toccata": (f"{TOCCATA}/appcast.xml", "ee.enum.toccata",
                "GKa3ChynNrlZLjbTPuqSxdJrh281/oAXCkKxo5zDuC8="),
}
VERSION = r"([0-9]+\.[0-9]+\.[0-9]+),([1-9][0-9]*)"


def fetch(url, limit):
    return subprocess.check_output([
        "curl", "--fail", "--silent", "--show-error", "--location", "--proto", "=https",
        "--max-filesize", str(limit), "--max-time", "120", "--retry", "2", url
    ])


def require(ok, message):
    if not ok:
        raise ValueError(message)


def release(data, key, bundle):
    # Parse only the exact prefix covered by Sparkle's signature.
    body, marker, trailer = data.rpartition(b"<!-- sparkle-signatures:")
    match = re.fullmatch(rb"\s*edSignature: (\S+)\s+length: ([0-9]+)\s*-->\s*", trailer)
    require(marker and match and int(match[2]) == len(body), "Invalid feed signature block")
    key.verify(base64.b64decode(match[1], validate=True), body)
    channel = ET.fromstring(body).find("channel")
    require(channel is not None and channel.findtext(SP + "bundleIdentifier") == bundle,
            "Unexpected bundle identifier")
    item, = channel.findall("item")
    enclosure, = item.findall("enclosure")
    version = item.findtext(SP + "shortVersionString")
    build = item.findtext(SP + "version")
    require(re.fullmatch(VERSION, f"{version},{build}"), "Unexpected version")
    return version, build, enclosure.attrib


def refresh(app, original, verify_current=False):
    feed, bundle, encoded = APPS[app]
    key = Ed25519PublicKey.from_public_bytes(base64.b64decode(encoded))
    version, build, entry = release(fetch(feed, 1024**2), key, bundle)
    if app == "bassdrive-radio":
        folder = f"{RADIO}/download/v{version}"
        name = "Bassdrive-Radio-macOS.dmg"
        manifest = f"{folder}/SHA256SUMS.txt"
    else:
        folder = TOCCATA
        name = f"Toccata-{version}-{build}-macOS.dmg"
        manifest = f"{folder}/{name}.sha256"
    url = f"{folder}/{name}"
    require(entry["url"] == url, "Unexpected download URL")
    template, = re.findall(r'^  url "([^"]+)"$', original, re.M)
    require(template.replace("#{version.csv.first}", version).replace("#{version.csv.second}", build)
            == url, "Cask URL does not match release")
    (old, number), = re.findall(rf'^  version "{VERSION}"$', original, re.M)
    digest, = re.findall(r'^  sha256 "([0-9a-f]{64})"$', original, re.M)
    unchanged = (version, build) == (old, number)
    if unchanged and not verify_current:
        return original
    require(unchanged or (tuple(map(int, version.split("."))) >= tuple(map(int, old.split(".")))
                          and int(build) > int(number)), "Refusing a downgrade or reused build")
    hashes = fetch(manifest, 1024**2).decode()
    expected, = re.findall(rf"^([0-9a-f]{{64}}) +{re.escape(name)}$", hashes, re.M)
    image = fetch(url, 512 * 1024**2)
    require(len(image) == int(entry["length"]), "Wrong DMG length")
    require(hashlib.sha256(image).hexdigest() == expected, "DMG checksum mismatch")
    key.verify(base64.b64decode(entry[SP + "edSignature"], validate=True), image)
    require(not unchanged or expected == digest, "Changed checksum for existing version")
    return original.replace(f'  version "{old},{number}"', f'  version "{version},{build}"').replace(
        f'  sha256 "{digest}"', f'  sha256 "{expected}"')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", choices=APPS)
    parser.add_argument("--verify-current", action="store_true")
    args = parser.parse_args()
    path = ROOT / "Casks" / (args.app + ".rb")
    before = path.read_text()
    after = refresh(args.app, before, args.verify_current)
    if after != before:
        path.write_text(after)
    print(args.app, "updated" if after != before else "current")
