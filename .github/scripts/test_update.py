import base64
import hashlib
import re
import unittest
from unittest.mock import patch

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

import update


def encode(data):
    return base64.b64encode(data).decode()


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.key = Ed25519PrivateKey.generate()
        self.image = b"sample image"
        self.digest = hashlib.sha256(self.image).hexdigest()
        self.prepare("toccata")

    def prepare(self, app, version="1.2.3", build="100", override=None):
        self.app = app
        self.original = (update.ROOT / "Casks" / (app + ".rb")).read_text()
        feed, bundle, _ = update.APPS[app]
        public = self.key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        keys = patch.dict(update.APPS, {app: (feed, bundle, encode(public))})
        keys.start()
        self.addCleanup(keys.stop)
        self.original = re.sub(update.VERSION, "1.2.2,99", self.original)
        if app == "toccata":
            name = f"Toccata-{version}-{build}-macOS.dmg"
            url = f"{update.TOCCATA}/{name}"
            manifest = url + ".sha256"
        else:
            name = "Bassdrive-Radio-macOS.dmg"
            url = f"{update.RADIO}/download/v{version}/{name}"
            manifest = f"{update.RADIO}/download/v{version}/SHA256SUMS.txt"
        body = f"""<rss xmlns:sparkle="{update.SP[1:-1]}"><channel>
          <sparkle:bundleIdentifier>{bundle}</sparkle:bundleIdentifier>
          <item><sparkle:shortVersionString>{version}</sparkle:shortVersionString>
          <sparkle:version>{build}</sparkle:version>
          <enclosure url="{override or url}" length="{len(self.image)}"
          sparkle:edSignature="{encode(self.key.sign(self.image))}"/></item></channel></rss>""".encode()
        trailer = f"<!-- sparkle-signatures:\nedSignature: {encode(self.key.sign(body))}\nlength: {len(body)}\n-->"
        self.files = {feed: body + trailer.encode(), url: self.image,
                      manifest: f"{self.digest}  {name}\n".encode()}
        self.feed, self.url, self.manifest = feed, url, manifest

    def refresh(self):
        with patch.object(update, "fetch", lambda url, limit: self.files[url]):
            return update.refresh(self.app, self.original)

    def test_both_apps_and_retry(self):
        for app in update.APPS:
            self.prepare(app)
            self.original = self.refresh()
            self.assertIn('version "1.2.3,100"', self.original)
            self.assertIn(self.digest, self.original)
            del self.files[self.url]
            self.assertEqual(self.refresh(), self.original)

    def test_same_version_new_build(self):
        self.prepare("toccata", "1.2.3", "101")
        self.original = re.sub(update.VERSION, "1.2.3,100", self.original)
        self.assertIn('version "1.2.3,101"', self.refresh())

    def test_invalid_signature(self):
        self.files[self.feed] = self.files[self.feed].replace(b"1.2.3", b"1.2.4")
        with self.assertRaises(InvalidSignature):
            self.refresh()

    def test_wrong_image_even_with_matching_hash(self):
        image = b"broken image"
        self.files[self.url] = image
        self.files[self.manifest] = self.files[self.manifest].replace(
            self.digest.encode(), hashlib.sha256(image).hexdigest().encode())
        with self.assertRaises(InvalidSignature):
            self.refresh()

    def test_reject_checksum(self):
        self.files[self.manifest] = self.files[self.manifest].replace(self.digest.encode(), b"0" * 64)
        with self.assertRaises(ValueError):
            self.refresh()

    def test_reject_downgrade_and_unexpected_url(self):
        self.prepare("toccata", "0.0.1", "1")
        with self.assertRaises(ValueError):
            self.refresh()
        self.prepare("toccata", override="https://example.org/other.dmg")
        with self.assertRaises(ValueError):
            self.refresh()
