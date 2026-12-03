import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_interfaces,
    pytest.mark.historical_wan_interfaces_stats,
    pytest.mark.TestLan0BytesTXPingOptRebootAppliance
]
class TestLan0BytesTXPingOptRebootAppliance(SystemVxoaHistoricalWanInterfacesStatsTemp, FlowsHelpers, TestCase):
    """
    VXOA-28305: Run traffic, reboot the appliance, verify stats after appliance is up.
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

    def __reboot(self):
        self.spsessions[0].execute("wr m")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()
        session.waitForAppliancesToReboot([self.spsessions[0]])
        time.sleep(30)
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.spsessions_shell = ApplianceSession(self.sps[0])  # this is for shell command
        applianceCliToShell(self.spsessions_shell)

    def test_Lan0BytesTXPingOptRebootAppliance(self):
        self.systemVxoaHistoricalWanInterfacesStatsTemp()
        self.step.genInfo("Reboot appliance.")
        self.__reboot()
        self.send_Verify_Traffic(self.tgs[1], self.tgs[0])

