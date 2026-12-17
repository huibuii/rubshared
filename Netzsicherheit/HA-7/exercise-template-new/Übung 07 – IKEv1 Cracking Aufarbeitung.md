# Übung 07 – IKEv1 Cracking: Aufarbeitung

Dec 17, 2026 · @Nick

Diese Übung ist eine **Offline-Wörterbuch-Attacke auf IKEv1 Aggressive Mode mit Passwort-Authentifizierung (PSK)**: Aus einem mitgeschnittenen Handshake (PCAP) rechnest du für jedes Passwort aus dem Wörterbuch den Hash `prf2` nach und vergleichst ihn mit dem echten `prf2` aus Nachricht m2. Bei Übereinstimmung hast du das Passwort. Abgabe bis Dec 18, 2026, 12:00 Uhr.

## Das große Ganze: Wozu IPSec, IKE und diese Übung?

Wenn eine Organisation Mitarbeitern Zugang zu einem internen Netz geben will, nutzt man oft ein **VPN**. Eine verbreitete Technologie dafür ist **IPSec**. IPSec besteht aus zwei Teilen:

1. **IKE (Internet Key Exchange)** – handelt *vorab* aus, welche Algorithmen und vor allem welche Schlüssel verwendet werden. Die beiden Seiten authentifizieren sich hier gegenseitig.
2. **IPSec selbst (AH/ESP)** – verschlüsselt danach die eigentlichen Nutzdaten mit den ausgehandelten Schlüsseln.

IKE ist also der *Handschlag vor dem Gespräch*. Es setzt sich aus drei älteren Protokollen zusammen (Oakley, ISAKMP, SKEME) – die Namen musst du nur grob einordnen können, wichtig ist das ISAKMP-Paketformat, weil du es später im PCAP parst.

**Worum es in dieser Übung geht:** IKE kann sich per Passwort (Pre-Shared Key) authentifizieren. In einer bestimmten Betriebsart – dem *Aggressive Mode* – ist das Passwort angreifbar, weil ein Angreifer, der den Handshake mitschneidet, das Passwort **offline** durchprobieren kann. Genau diesen Angriff baust du nach.

## IKE-Phasen

- **Phase 1:** Parteien authentifizieren sich, handeln Diffie-Hellman-Schlüssel + frische Nonces aus. *Hier passiert der Angriff.*
- **Phase 2:** Verfeinert den Schlüssel, legt IPSec-Modus (AH/ESP) und erreichbare IPs fest. Für die Übung irrelevant.

## Phase-1-Modi: Main vs. Aggressive

|  | Main Mode | Aggressive Mode |
| --- | --- | --- |
| Nachrichten | 6 | 3 |
| Sicherheit | höher | geringer |
| ID/Hash | verschlüsselt | **im Klartext sichtbar** |

Der Aggressive Mode ist schneller, schickt den auth-relevanten Hash aber offen übers Netz – das ist die Schwachstelle.

## Authentifizierungs-Varianten

IKE kennt drei: **Signatur** (Zertifikat), **Public-Key-Verschlüsselung** und **Passwort (PSK)**. In dieser Übung geht es nur um PSK: beide Seiten kennen ein geheimes Passwort, das in die Schlüsselableitung einfließt.

## Aggressive Mode: der Handshake (m1, m2, m3)

- **m1 (Initiator → Responder):** Header mit `cky_I` (zufällig) und `cky_R = 0`; dazu `proposals`, DH-Wert `g^x`, Nonce `n_I`, und seine ID `ID_I`.
- **m2 (Responder → Initiator):** setzt `cky_R`; schickt eigene `proposals`, `g^y`, `n_R`, `ID_R` – und den **Hash `prf2`**. Genau diesen Hash greifst du an.
- **m3 (Initiator → Responder):** bestätigt mit `prf1` (gleiche Konstruktion, nur mit vertauschten Rollen).

`prf2` wird in zwei Stufen gebildet: erst ein Schlüssel `k` aus Passwort + Nonces, dann der Hash `k` über die öffentlichen Handshake-Werte.

## Warum ist das knackbar?

Alle Werte, die in `prf2` einfließen, stehen **im Klartext im PCAP** – bis auf eins: das Passwort. Du musst also nichts brechen, sondern nur **raten und nachrechnen**: Nimm ein Passwort aus dem Wörterbuch, rechne `prf2` nach, vergleiche mit dem echten `prf2`. Treffer = Passwort gefunden. Das geht offline und beliebig schnell – deshalb ist Aggressive Mode mit schwachem PSK unsicher.

## Der Kern: die zwei Formeln

Schritt 1 – Schlüssel aus Passwort und Nonces (HMAC, Passwort ist der Key):

```latex
k = \operatorname{HMAC}_{\text{psk}}(n_I \,\|\, n_R)
```

Schritt 2 – der eigentliche Hash (HMAC mit `k` als Key), so wie der Responder ihn baut:

```latex
prf2 = \operatorname{HMAC}_{k}\bigl(g^{y} \,\|\, g^{x} \,\|\, cky_R \,\|\, cky_I \,\|\, SA_I \,\|\, ID_R\bigr)
```

`\|` = Byte-Konkatenation. Die **Reihenfolge und welche HMAC-Hashfunktion** (MD5 oder SHA-1, steht in den proposals) sind entscheidend – prüfe sie gegen die mitgelieferten Unit-Tests mit dem *simple*-PCAP, bevor du das echte knackst.

## Deine Aufgabe konkret

Schreibe ein **Python-3-Script** mit Scapy, das:

1. die relevanten Werte aus der PCAP-Datei extrahiert,
2. für **jedes Passwort** aus dem Wörterbuch `prf2` nachrechnet,
3. es mit dem echten `prf2` aus m2 vergleicht,
4. bei Treffer das Passwort ausgibt und sich beendet.

Wichtig: **generisch** bleiben – keine fest codierten Byte-Positionen (gibt Punktabzug), muss auch mit anderem PCAP laufen. Reihenfolge beim Entwickeln: erst mit `-simple` PCAP + Unit-Tests prüfen, dann das echte knacken. Die vorgegebenen Template-Dateien **musst** du verwenden, sonst 0 Punkte.

## Welche Werte du aus dem PCAP brauchst

| Wert | Bedeutung | Quelle im Handshake |
| --- | --- | --- |
| `cky_I`, `cky_R` | Cookies beider Seiten | ISAKMP-Header |
| `g^x`, `g^y` | DH-Public-Keys (Key Exchange) | m1 / m2 |
| `n_I`, `n_R` | Nonces | m1 / m2 |
| `SA_I` | SA-Payload ab DOI bis Ende | m1 |
| `ID_R` | ID-Typ ‖ Protocol ‖ Port ‖ ID-Daten | m2 |
| `prf2` | der Ziel-Hash | m2 (Hash-Payload) |

`SA_I` ist die ISAKMP Security Association Payload **ab dem DOI-Wert** bis zum Ende. `ID_R` ist der komplette ID-Payload-Körper (Typ, Protocol-ID, Port, Daten).

## Praktische Umsetzung

- **Scapy:** `from scapy.all import *`, `rdpcap(datei)` lädt die Pakete; über ISAKMP-Layer iterieren (`pkt[ISAKMP]`, Payloads durchlaufen) statt feste Offsets.
- **HMAC:** `import hmac, hashlib` – `hmac.new(key, msg, hashlib.md5/sha1).digest()`. Hashfunktion aus den proposals ableiten, nicht fest annehmen.
- **Hex:** `binascii.hexlify()` zum Vergleichen/Debuggen.
- Alles als **Bytes** verketten (nicht Strings); Passwörter aus dem Wörterbuch ggf. `.encode()`.

## Abgabe

Frist: **Fr, 18.12.2026, 12:00 Uhr**, elektronisch im Moodle-Kurs. Abzugeben als ZIP: `main.py`, `ikev1_payloadParser.py`, `ikev1_pcapReader.py`, die beiden PCAPs, die Wörterbücher, `requirement.txt` und `default.nix` (beide *do not touch*). Zusätzlich das gefundene Passwort der `ikev1-psk-aggressive-mode.pcapng` auf der E-Learning-Plattform eintragen.

## Fahrplan zur Lösung

**Dateistatus:**

- `ikev1_pcapReader.py` – fertig, nicht anfassen.
- `ikev1_payloadParser.py` – 7 Funktionen implementieren (+ die Konstanten `ISAKMP_KEX_NAME` und `ISAKMP_NONCE_NAME`, die `main.py` erwartet).
- `main.py` – `bytesToHex`, `computeKeyFromValues`, `computeHashRFromValues` und den `__main__`-Block ausfüllen. Alles oberhalb der Trennlinie nicht verändern.

**Vorgehen (test-driven):** `python main.py` startet die Unit-Tests gegen das *simple*-PCAP. Erst alle Tests grün → dann stimmen deine Parser. Danach die Crack-Schleife, zuletzt auf echtes PCAP/Dict umstellen.

### Schritt 1 – Parser (ikev1\_payloadParser.py)

Jede Funktion wird von genau einem Unit-Test geprüft. Nicht slicen, sondern über die scapy-Layer gehen.

| Funktion | Rückgabe | Hinweis |
| --- | --- | --- |
| `getIniatorSAPacket` | ISAKMP-Layer von m1 | erstes ISAKMP-Paket der Liste |
| `getResponderSAPacket` | ISAKMP-Layer von m2 | zweites ISAKMP-Paket |
| `getPayloadFromISAKMP(p,name)` | `load`-Bytes des Payloads | Payload-Kette durchlaufen, Layer per Name finden, dessen `load` zurück |
| `getCookieFromISAKMP(p,resp)` | Cookie-Bytes | ISAKMP-Header-Felder `init_cookie` / `resp_cookie` |
| `getSAPayloadFromInitPacket` | SA-Payload ab DOI | SA-Layer nehmen, Body ab DOI bis Ende |
| `getResponderIDFromRespPacket` | IDType‖ProtoID‖Port‖load | die Felder des ID-Payloads zusammensetzen |
| `getRespHashfromPacket` | prf2-Bytes | `load` des Hash-Payloads aus m2 |

Konstanten oben ins Modul: `ISAKMP_KEX_NAME` / `ISAKMP_NONCE_NAME` auf die scapy-Layernamen (Key Exchange bzw. Nonce) setzen.

### Schritt 2 – Krypto (main.py)

- `bytesToHex` → `binascii.hexlify`.
- `computeKeyFromValues` → `k = HMAC(psk, n_I ‖ n_R)`.
- `computeHashRFromValues` → `prf2 = HMAC(k, g^y ‖ g^x ‖ cky_R ‖ cky_I ‖ SA_I ‖ ID_R)`.

Hashfunktion (MD5/SHA-1) **nicht** hart kodieren, sondern aus den proposals ableiten (generisch). `values` als eigenes dict/Objekt entwerfen, das alle extrahierten Werte + das Kandidat-Passwort trägt.

### Schritt 3 – Crack-Schleife (**main**)

1. PCAP öffnen, ISAKMP-Pakete holen.
2. Alle Werte **einmal** extrahieren (Cookies, KEX, Nonces, SA\_I, ID\_R, Ziel-Hash).
3. Wörterbuch zeilenweise lesen (`.encode()` für bytes).
4. Pro Passwort `k` und `prf2` berechnen, mit dem Ziel-Hash vergleichen; Treffer → ausgeben + `break`.
5. Das `raise NotImplementedError` im `__main__` entfernen.

### Schritt 4 – Scharf schalten

simple grün + einfaches Passwort gefunden → in `main.py` Zeilen 1–2 ein- und 4–5 auskommentieren (echtes PCAP + `list.txt`), laufen lassen, Passwort auf der E-Learning-Plattform eintragen.

**Stolperfallen:** Reihenfolge in `prf2` (g^y vor g^x, cky\_R vor cky\_I) · `SA_I` ab DOI, nicht der ganze Payload · alles als bytes verketten · keine festen Byte-Offsets (Punktabzug) · die Tests nutzen `raw(layer)` für ganze Pakete – für Teilwerte brauchst du die `load`-Bytes.
