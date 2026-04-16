from ryu.base import app_manager										
from ryu.controller import ofp_event									
from ryu.controller.handler import CONFIG_DISPATCHER, MAIN_DISPATCHER
from ryu.controller.handler import set_ev_cls							
from ryu.ofproto import ofproto_v1_3									
from ryu.lib.packet import packet										
from ryu.lib.packet import ethernet		
from ryu.lib.packet import arp
from ryu.lib.packet import ipv4
from ryu.lib.packet import icmp								
from ryu.lib.packet import ether_types


class MyL2Switch(app_manager.RyuApp):
	OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]
	
	def __init__(self, *args, **kwargs):
		super(MyL2Switch, self).__init__(*args, **kwargs)

		self.graph = {
			's1': ['s2', 's3'],
			's2': ['s1'],
			's3': ['s1']
		}

		self.host_location = {
			'10.0.0.1': 's2',
			'10.0.0.2': 's2',
			'10.0.0.3': 's3'
		}

		self.swList = []
		self.hostDB = {}
		self.paths = {}

	def add_flow(self, datapath, match, actions, priority=0):
		ofproto = datapath.ofproto
		
		inst = [datapath.ofproto_parser.OFPInstructionActions(
			ofproto.OFPIT_APPLY_ACTIONS, actions)]
		
		mod = datapath.ofproto_parser.OFPFlowMod(
			datapath=datapath,
			cookie=0, cookie_mask=0,
			table_id=0,
			command=ofproto.OFPFC_ADD,
			idle_timeout=0, hard_timeout=0,
			priority=priority,
			buffer_id=ofproto.OFP_NO_BUFFER,
			out_port=ofproto.OFPP_ANY,
			out_group=ofproto.OFPG_ANY,
			flags=0,
			match=match,
			instructions=inst)
		
		datapath.send_msg(mod)

	@set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)	
	def switch_features_handler(self, ev):
		msg = ev.msg
		dp = msg.datapath
		ofproto = dp.ofproto
		
		self.swList.append(dp)
		
		match = dp.ofproto_parser.OFPMatch(eth_type=0x806)
		actions = [
			dp.ofproto_parser.OFPActionOutput(ofproto.OFPP_FLOOD, 0),
			dp.ofproto_parser.OFPActionOutput(
				ofproto.OFPP_CONTROLLER,
				ofproto.OFPCML_NO_BUFFER)
		]
		
		self.add_flow(dp, match, actions)

	def find_path(self, src, dst):
		from collections import deque

		queue = deque([[src]])
		visited = set()

		while queue:
			path = queue.popleft()
			node = path[-1]

			if node == dst:
				return path

			if node not in visited:
				visited.add(node)
				for n in self.graph.get(node, []):
					queue.append(path + [n])

		return []

	@set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
	def _packet_in_handler(self, ev):
		msg = ev.msg
		in_port = msg.match['in_port']
		dp = msg.datapath
		dpid = dp.id

		pkt = packet.Packet(msg.data)
		pkt_arp = pkt.get_protocol(arp.arp)
		pkt_ip = pkt.get_protocol(ipv4.ipv4)
		pkt_icmp = pkt.get_protocol(icmp.icmp)

		# -------- ARP Handling --------
		if pkt_arp:
			print("receiving arp packet")

			sipv4 = pkt_arp.src_ip
			self.hostDB[sipv4] = in_port

			match = dp.ofproto_parser.OFPMatch(
				eth_type=0x800,
				ip_proto=0x01,
				ipv4_dst=sipv4
			)

			actions = [
				dp.ofproto_parser.OFPActionOutput(in_port, 0),
				dp.ofproto_parser.OFPActionOutput(
					dp.ofproto.OFPP_CONTROLLER,
					dp.ofproto.OFPCML_NO_BUFFER)
			]

			self.add_flow(dp, match, actions, 1)

			print("install flow rule: match: ICMP to " + sipv4 + " output:" + str(in_port))

		# -------- ICMP Handling --------
		if pkt_ip and pkt_icmp:
			src = pkt_ip.src
			dst = pkt_ip.dst

			print("ICMP Packet:", src, "->", dst)

			src_sw = self.host_location[src]
			dst_sw = self.host_location[dst]

			path = self.find_path(src_sw, dst_sw)

			host_map = {
				"10.0.0.1": "h1",
				"10.0.0.2": "h2",
				"10.0.0.3": "h3"
			}

			path_str = host_map[src]

			for sw in path:
				path_str += " -> " + sw

			path_str += " -> " + host_map[dst]

			print("\n=== FULL PATH TRACE ===")
			print(path_str)
			print("=======================\n")