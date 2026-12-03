import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_interfaces,
    pytest.mark.historical_wan_interfaces_stats,
    pytest.mark.TestWan1BytesTXPassThroughUnshaped
]
class TestWan1BytesTXPassThroughUnshaped(SystemVxoaHistoricalWanInterfacesStatsTemp, FlowsHelpers, TestCase):
    """
    VXOA-28087: WAN1 - Verify Passthrough unshaped traffic
    author: ytan
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def init(self):
        if self.tb_para['testbed_type'] == 'hardware':
            self.tgs = createSpecificTgInfos(["autopfb-tga2", "autopfb-tgb2"], params_match_rule="full")
            self.interface_name = "twan1"  # wan0, wan1, lan0, lan1 ...

        else:
            self.tgs = createSpecificTgInfos(["autoul-tga2", "autoul-tgb2"], params_match_rule="full")  # This name is from Components section
            self.interface_name = "wan1"  # wan0, wan1, lan0, lan1 ...
        #self.tgs = createSpecificTgInfos(["autoul-tga2", "autoul-tgb2"], params_match_rule="full")  # This name is from Components section
        self.tunnel_mode = "tcp"
        #self.interface_name = "wan1"  # wan0, wan1, lan0, lan1 ...
        self.protocol_type = "ping"  # ping, tcp, udp
        # optimized, pass-through, pass-through-unshaped
        self.traffic_type = "pass-through-unshaped"
        # bytes_tx,bytes_rx,pkts_tx,pkts_rx,ohead_bytes_tx,ohead_bytes_rx,ohead_pkts_tx,ohead_pkts_rx,fwdrops_bytes_tx,fwdrops_bytes_rx,fwdrops_pkts_tx,fwdrops_pkts_rx
        self.verify_field = "bytes_rx"
        self.duration = 60
        self.server_ip = self.tb_para["wanem2-eth1"]

    def before(self):
        pass

    def test_Wan1BytesTXPassThroughUnshaped(self):
        self.systemVxoaHistoricalWanInterfacesStatsTemp()


