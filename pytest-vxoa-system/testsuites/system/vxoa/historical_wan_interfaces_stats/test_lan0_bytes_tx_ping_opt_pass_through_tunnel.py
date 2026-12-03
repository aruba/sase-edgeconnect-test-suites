import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_interfaces,
    pytest.mark.historical_wan_interfaces_stats,
    pytest.mark.TestLan0BytesTXPingOptPassThroughTunnel
]
class TestLan0BytesTXPingOptPassThroughTunnel(SystemVxoaHistoricalWanInterfacesStatsTemp, FlowsHelpers, TestCase):
    """
    VXOA-28290: Verify Interface stats with pass through tunnel
    author: ytan
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def init(self):
        if self.tb_para['testbed_type'] == 'hardware':
            self.tgs = createSpecificTgInfos(["autopfb-tga1", "autopfb-tgb1"], params_match_rule="full")
            self.interface_name = "tlan0"  # wan0, wan1, lan0, lan1 ...

        else:
            self.tgs = createSpecificTgInfos(["autoul-tga1", "autoul-tgb1"], params_match_rule="full")  # This name is from Components section
            self.interface_name = "lan0"  # wan0, wan1, lan0, lan1 ...
        #self.tgs = createSpecificTgInfos(["autoul-tga1", "autoul-tgb1"], params_match_rule="full")  # This name is from Components section
        self.tunnel_mode = "udp"
        #self.interface_name = "lan0"  # wan0, wan1, lan0, lan1 ...
        self.protocol_type = "ping"  # ping, tcp, udp
        # optimized, pass-through, pass-through-unshaped
        self.traffic_type = "pass-through"
        # bytes_tx,bytes_rx,pkts_tx,pkts_rx,ohead_bytes_tx,ohead_bytes_rx,ohead_pkts_tx,ohead_pkts_rx,fwdrops_bytes_tx,fwdrops_bytes_rx,fwdrops_pkts_tx,fwdrops_pkts_rx
        self.verify_field = "bytes_tx"
        self.sys_max_bw = 4000

    def before(self):
        deleteTunnel(self.spsessions)
        self.tunnels=[]
        self.wanIPs = [[self.tb_para['vxa-wan0-ip'], self.tb_para['tgb1-eth1']]]
        for i, wanIP in enumerate(self.wanIPs):
            tunnel_a = "%s_to_%s_%s" % (self.sps[0]['name'], self.traffic_type, i)
            self.tunnels.append(tunnel_a)

            self.spsessions[0].execute("interface tunnel %s create %s %s 32 auto no_encap" % (tunnel_a, self.tb_para['vxa-wan0-ip'], self.tb_para['tgb1-eth1']))
            self.spsessions[0].execute("interface tunnel %s admin up" % tunnel_a)

        self.step.genStep("Verify tunnel(s) is up.")
        for tunnel in self.tunnels:
            assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], tunnel))

        self.step.genInfo("Sleep 15 seconds.")
        time.sleep(15)

        for i, tunnel in enumerate(self.tunnels):
            # Configure route policy with following destinations:

            # Send icmp traffic with specific destination
            self.step.genStep("Configure router policy, set destination to %s. Send icmp traffic." % (tunnel))
            map(lambda x: deleteRoutePolicies(x), self.spsessions)
            self.spsessions[0].execute("route-map map1 10 match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.tb_para['tga1-eth1'], self.tb_para['tgb1-eth1']))
            self.spsessions[0].execute("route-map map1 10 set tunnel %s if-down pass-through" % tunnel)

    def test_Lan0BytesTXPingOptPassThroughTunnel(self):
        self.before()
        if self.protocol_type == "ping":
            self.protocol_type = "icmp"

        self.send_Verify_Traffic(self.tgs[1], self.tgs[0])
        self.after()


