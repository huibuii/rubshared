from scapy.all import *
import hashlib
from scapy.layers.isakmp import (
    ISAKMP,
    ISAKMP_payload_SA,
    ISAKMP_payload_ID,
    ISAKMP_payload_Hash,
)

def getIniatorSAPacket(packets: []) -> scapy.layers.isakmp.ISAKMP:
    for packet in packets:
        if packet.haslayer(ISAKMP_payload_SA):
            isakmp = packet[ISAKMP]
            if isakmp.resp_cookie == b"\x00" * 8:
                return isakmp

def stripheader(layer):
    whole = raw(layer)
    rest  = raw(layer.payload) if layer.payload else b""
    own   = whole[:len(whole) - len(rest)]
    return own[4:]

def getResponderSAPacket(packets: []) -> scapy.layers.isakmp.ISAKMP:
    for packet in packets:
        if packet.haslayer(ISAKMP_payload_SA):
            isakmp = packet[ISAKMP]
            if isakmp.resp_cookie != b"\x00" * 8:
                return isakmp

# name == payload name
def getPayloadFromISAKMP(packet: scapy.layers.isakmp.ISAKMP, name: str) -> bytes:
    return stripheader(packet[name])

# forResponder == True/False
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

def getEncryptedData(packets, senderIP):
    # TODO Your Code here

