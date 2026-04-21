"""
Simple QoS Priority Controller - POX
Student: ISHANIKA VINUTHAN | PES2UG24CS911
Problem 16: Prioritize traffic types using SDN rules
"""

from pox.core import core
from pox.lib.util import dpidToStr
import pox.openflow.libopenflow_01 as of
from pox.lib.packet.ethernet import ethernet
from pox.lib.packet.ipv4 import ipv4
from pox.lib.packet.icmp import icmp
from pox.lib.packet.tcp import tcp
from pox.lib.packet.udp import udp

log = core.getLogger()

# Priority levels
PRIORITY_HIGH   = 300   # ICMP (e.g., ping/control traffic)
PRIORITY_MEDIUM = 200   # TCP  (e.g., web/file transfer)
PRIORITY_LOW    = 100   # UDP  (e.g., video/bulk)
PRIORITY_DEFAULT = 10   # everything else

class QoSController(object):

    def __init__(self):
        core.openflow.addListeners(self)
        self.mac_to_port = {}   # {dpid: {mac: port}}
        log.info("QoS Priority Controller started")

    # ------------------------------------------------------------------ #
    #  Switch connect / disconnect                                         #
    # ------------------------------------------------------------------ #
    def _handle_ConnectionUp(self, event):
        dpid = dpidToStr(event.dpid)
        log.info("Switch %s connected", dpid)
        self.mac_to_port.setdefault(event.dpid, {})

        # Install a low-priority table-miss rule so unknown packets come to us
        msg = of.ofp_flow_mod()
        msg.priority = 1
        msg.actions.append(of.ofp_action_output(port=of.OFPP_CONTROLLER))
        event.connection.send(msg)

    def _handle_ConnectionDown(self, event):
        log.info("Switch %s disconnected", dpidToStr(event.dpid))

    # ------------------------------------------------------------------ #
    #  Packet-In handler                                                   #
    # ------------------------------------------------------------------ #
    def _handle_PacketIn(self, event):
        packet  = event.parsed
        dpid    = event.dpid
        in_port = event.port

        if not packet.parsed:
            log.warning("Incomplete packet – ignoring")
            return

        # --- MAC learning ---
        self.mac_to_port[dpid][packet.src] = in_port
        out_port = self.mac_to_port[dpid].get(packet.dst, of.OFPP_FLOOD)

        # --- Determine traffic type and priority ---
        priority    = PRIORITY_DEFAULT
        traffic_type = "OTHER"

        ip_packet = packet.find('ipv4')
        if ip_packet:
            if packet.find('icmp'):
                priority     = PRIORITY_HIGH
                traffic_type = "ICMP (HIGH)"
            elif packet.find('tcp'):
                priority     = PRIORITY_MEDIUM
                traffic_type = "TCP  (MEDIUM)"
            elif packet.find('udp'):
                priority     = PRIORITY_LOW
                traffic_type = "UDP  (LOW)"

        log.info("[%s] port %s → %s | %s | priority=%d | out_port=%s",
                 dpidToStr(dpid), in_port,
                 packet.dst, traffic_type, priority, out_port)

        # --- Install flow rule (if destination is known) ---
        if out_port != of.OFPP_FLOOD:
         msg = of.ofp_flow_mod()
         msg.match = of.ofp_match.from_packet(packet, in_port)

         msg.priority = priority   # ✅ FIXED INDENTATION

         msg.idle_timeout = 10
         msg.hard_timeout = 30

         msg.actions.append(of.ofp_action_output(port=out_port))

         event.connection.send(msg)

         log.info("Flow rule installed: priority=%d → port %s", priority, out_port)
        else:
            # Flood while MAC is unknown
            msg = of.ofp_packet_out()
            msg.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
            msg.data    = event.ofp
            msg.in_port = in_port
            event.connection.send(msg)

def launch():
    core.registerNew(QoSController)
