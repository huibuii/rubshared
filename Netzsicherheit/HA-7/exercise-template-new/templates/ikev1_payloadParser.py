from scapy.all import *
import hashlib
from scapy.layers.isakmp import (
    ISAKMP,
    ISAKMP_payload_SA,
    ISAKMP_payload_ID,
    ISAKMP_payload_Hash,
)


def stripheader(layer):
    whole = raw(layer)
    rest  = raw(layer.payload) if layer.payload else b""
    own   = whole[:len(whole) - len(rest)]
    return own[4:]

def getIniatorSAPacket(packets: []) -> scapy.layers.isakmp.ISAKMP:
    for packet in packets:
        if packet.haslayer(ISAKMP_payload_SA):
            isakmp = packet[ISAKMP]
            if isakmp.resp_cookie == b"\x00" * 8:
                return isakmp

def getResponderSAPacket(packets: []) -> scapy.layers.isakmp.ISAKMP:
    for packet in packets:
        if packet.haslayer(ISAKMP_payload_SA):
            isakmp = packet[ISAKMP]
            if isakmp.resp_cookie != b"\x00" * 8:
                return isakmp


def getPayloadFromISAKMP(packet: scapy.layers.isakmp.ISAKMP, name: str) -> bytes:
    return stripheader(packet[name])

def getCookieFromISAKMP(respPacket: scapy.layers.isakmp.ISAKMP, responderCookie: bool) -> bytes:
    if responderCookie is True:
        return respPacket.resp_cookie
    else:
        return respPacket.init_cookie


def getSAPayloadFromInitPacket(packet: scapy.layers.isakmp.ISAKMP) -> bytes:
    return stripheader(packet[ISAKMP_payload_SA])

def getResponderIDFromRespPacket(packet: scapy.layers.isakmp.ISAKMP) -> bytes:
    # Responder ID consist of  IDType||ProtoID||Port||load
    return stripheader(packet[ISAKMP_payload_ID])

def getRespHashfromPacket(packet: scapy.layers.isakmp.ISAKMP) -> bytes:
    # TODO Get the hash value to compare your computed value against
    return bytes(packet[ISAKMP_payload_Hash].load)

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