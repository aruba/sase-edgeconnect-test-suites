import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_interfaces,
    pytest.mark.historical_wan_interfaces_stats,
    pytest.mark.TestLan0BytesTXPingOptLinkFlap
]
class TestLan0BytesTXPingOptLinkFlap(SystemVxoaHistoricalWanInterfacesStatsTemp, FlowsHelpers, TestCase):
    """
    VXOA-28304: Link flap, verify stats after link is up.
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
        self.traffic_type = "optimized"
        # bytes_tx,bytes_rx,pkts_tx,pkts_rx,ohead_bytes_tx,ohead_bytes_rx,ohead_pkts_tx,ohead_pkts_rx,fwdrops_bytes_tx,fwdrops_bytes_rx,fwdrops_pkts_tx,fwdrops_pkts_rx
        self.verify_field = "bytes_tx"

    def before(self):
        pass

    def test_Lan0BytesTXPingOptLinkFlap(self):
        self.restoreInterfaces([self.spsessions[0]], [self.sps[0]])
        self.systemVxoaHistoricalWanInterfacesStatsTemp()
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.step.genInfo('Shutdown link of %s' % self.interface_name)
        self.spsessions_shell.execute("ip link set %s down" % self.interface_name)
        time.sleep(10)
        self.restoreInterfaces([self.spsessions[0]], [self.sps[0]])
        self.step.genInfo('Bring up link of %s' % self.interface_name)
        self.spsessions_shell.execute("ip link set %s up" % self.interface_name)
        time.sleep(10)
        self.send_Verify_Traffic(self.tgs[1], self.tgs[0])



