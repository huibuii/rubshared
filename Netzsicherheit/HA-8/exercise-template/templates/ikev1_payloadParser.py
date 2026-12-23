import hashlib
from scapy.all import *
from Crypto.Cipher import AES, DES3
from scapy.layers.inet import IP
from scapy.packet import Raw
from scapy.layers.isakmp import (
    ISAKMP,
    ISAKMP_payload_SA,
    ISAKMP_payload_ID
    )

def getIniatorSAPacket(packets: []) -> scapy.layers.isakmp.ISAKMP:
    for packet in packets:
        if packet.haslayer(ISAKMP_payload_SA):
            if packet[ISAKMP].resp_cookie == b"\x00" * 8:
                return packet

def stripheader(layer):
    whole = raw(layer)
    rest  = raw(layer.payload) if layer.payload else b""
    own   = whole[:len(whole) - len(rest)]
    return own[4:]

def getAlg(initPacket: scapy.layers.isakmp.ISAKMP):
    transforms = dict(initPacket[ISAKMP_payload_SA].prop.trans.transforms)
    alg = transforms.get("Hash")
    if alg is None:
        raise ValueError("Kein Hash-Algorithmus in den Transforms gefunden")

    alg = str(alg).upper()
    if alg in ("SHA", "SHA1"):
        return hashlib.sha1
    if alg == "MD5":
        return hashlib.md5
    if alg == "SHA256":
        return hashlib.sha256
    raise ValueError(f"Unbekannter Hash-Algorithmus: {alg}")


def getResponderSAPacket(packets: []) -> scapy.layers.isakmp.ISAKMP:
    for packet in packets:
        if packet.haslayer(ISAKMP_payload_SA):
            if packet[ISAKMP].resp_cookie != b"\x00" * 8:
                return packet


def getPayloadFromISAKMP(packets, senderIP, name) -> bytes:
    for packet in packets:
        if packet.haslayer(name) and packet[IP].src == senderIP:
            return stripheader(packet[name])


def getCookieFromISAKMP(respPacket: scapy.layers.isakmp.ISAKMP, responderCookie: bool) -> bytes:
    if responderCookie is True:
        return respPacket.resp_cookie
    else:
        return respPacket.init_cookie

def getSAPayloadFromInitPacket(packet: scapy.layers.isakmp.ISAKMP) -> bytes:
    return stripheader(packet[ISAKMP_payload_SA])

def getResponderIDFromRespPacket(packet: scapy.layers.isakmp.ISAKMP) -> bytes:

    return stripheader(packet[ISAKMP_payload_ID])

def getEncryptedData(packets, senderIP):
    for packet in packets:

        if packet.haslayer(Raw) and (packet[ISAKMP].flags & 1) and packet[ISAKMP].exch_type == 2 and packet[IP].src == senderIP:
            return raw(packet[Raw])


def getCipher(packet: scapy.layers.isakmp.ISAKMP):
    transforms = dict(packet[ISAKMP_payload_SA].prop.trans.transforms)
    enc = transforms.get("Encryption")
    if enc == "AES-CBC":
        return AES, transforms["KeyLength"] // 8, AES.block_size
    if enc == "3DES-CBC":
        return DES3, 24, DES3.block_size
    raise ValueError(f"Unbekannte Cipher: {enc}")



