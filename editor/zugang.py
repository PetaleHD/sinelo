"""Anmeldung über Cloudflare Access und Schutz vor fremden Schreibzugriffen (CSRF).

Muster wie ~/hub/portal/web.py: Jede Anfrage braucht ein gültiges Cf-Access-Jwt-Assertion-Token
(RS256, Schlüssel vom Team, Aussteller = Team-Domain, Zielgruppe = AUD aus Datei). Ohne Token wird nichts
ausgeliefert, auch keine statischen Dateien. Fällt der Abruf der Schlüssel aus, wird abgelehnt.
"""
import hashlib
import hmac
import secrets
import sys
from pathlib import Path

import jwt


class Zugang:
    def __init__(self, konfig, jwks=None):
        self.team = konfig["team"].rstrip("/")
        self.aud_datei = Path(konfig["aud_datei"]).expanduser()
        self.erlaubte = set(konfig["erlaubte_emails"])
        # Cloudflare lehnt den Standard-User-Agent von urllib ab
        self.jwks = jwks or jwt.PyJWKClient(f"{self.team}/cdn-cgi/access/certs", lifespan=3600,
                                            headers={"User-Agent": "sinelo-editor"})
        self._csrf_geheimnis = secrets.token_bytes(32)   # neu bei jedem Start: Seite danach neu laden

    def aud(self):
        try:
            return self.aud_datei.read_text(encoding="utf-8").strip()
        except OSError:
            return ""

    def pruefe(self, token):
        """Gibt die Claims zurück oder None. Wirft nie."""
        kennung = self.aud()
        if not kennung or not token or len(token) > 8192:
            return None
        try:
            schluessel = self.jwks.get_signing_key_from_jwt(token).key
            claims = jwt.decode(token, schluessel, algorithms=["RS256"], audience=kennung, issuer=self.team,
                                options={"require": ["exp", "iat", "iss", "aud"]}, leeway=30)
        except Exception as e:   # auch Netzfehler beim Abruf der Schlüssel: lieber ablehnen
            print(f"Token abgelehnt: {type(e).__name__}", file=sys.stderr)
            return None
        email = str(claims.get("email", "")).strip().lower()
        if self.erlaubte and email not in self.erlaubte:
            print("Token abgelehnt: E-Mail nicht freigegeben", file=sys.stderr)
            return None
        return claims

    def csrf_token(self, claims):
        """An die Sitzung gebundenes Token (E-Mail bzw. sub), steht als <meta> in der Seite."""
        wer = (claims.get("email") or claims.get("sub") or "").encode()
        return hmac.new(self._csrf_geheimnis, b"csrf:" + wer, hashlib.sha256).hexdigest()

    def csrf_ok(self, claims, wert):
        return bool(wert) and hmac.compare_digest(self.csrf_token(claims), str(wert))
