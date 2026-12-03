import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_interfaces,
    pytest.mark.historical_wan_interfaces_stats,
    pytest.mark.TestLan0BytesTXPingOptDRCEnabled
]
class TestLan0BytesTXPingOptDRCEnabled(SystemVxoaHistoricalWanInterfacesStatsTemp, FlowsHelpers, TestCase):
    """
    VXOA-28289: Verify Interface stats with DRC enabled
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
        self.sys_max_bw = 4000

    def before(self):
        for spsession in self.spsessions:
            spsession.execute("system bandwidth wan0 rx-target %d" % self.sys_max_bw)

    def test_Lan0BytesTXPingOptDRCEnabled(self):
        self.systemVxoaHistoricalWanInterfacesStatsTemp()


