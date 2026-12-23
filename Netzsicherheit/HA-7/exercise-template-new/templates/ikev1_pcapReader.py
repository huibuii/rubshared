from scapy.all import ISAKMP, PacketList, rdpcap


def openPCAPFile(path: str) -> PacketList:
    return rdpcap(path)


def getISAKMPPackets(packets: PacketList) -> list:
    return [packet[ISAKMP] for packet in packets if ISAKMP in packet]
