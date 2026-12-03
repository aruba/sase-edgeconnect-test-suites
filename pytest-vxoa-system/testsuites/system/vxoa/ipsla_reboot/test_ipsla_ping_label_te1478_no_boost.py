import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_misc,
    pytest.mark.test_ipsla_ping_label_te1478_no_boost
]
class TestIpslaPingLabelTE1478(SystemVxoaIPSLARebootTemp,FlowsHelpers,TestCase):
    """
    This testcase is to automate steps from below TE
    TE-1478: [VXOA-81210] IPSLA flows are showing as optimised even though boost has been removed from appliances
    author: Daneswari
    Steps:
    1. Add new labels
    2. Verify added labels
    3. Setup and apply overlays
    4. Configure IPSLA for ping with source as tunnel and verify state
    5. Disable boost and verify IPSLA flows
    """

    def init(self):
        self.ipsla_manager = self.ip_ipsla_manager = 'MGR_ip-monitor_te1478'
        self.source_interface_label = "MPLS"
        self.remote_ip = self.tb_para['TG2_DPIP']#"<redacted-ip>"

    def test_ipsla_ping_label_te1478_no_boost(self):
        self.addNewLabel()
        self.verifyAddedLables()
        self.overlaysSetupAndApply()
        self.spsession.execute("no cli session paging enable")
        response = self.spsession.execute("show tunnel")
        self.tunnel_name = re.search(rf'Tunnel (.*VXB.*{self.source_interface_label}).*state', response).group(1)

        self.configIPSLAForPing(remote_ip=self.remote_ip, source="tunnel", tunnel=self.tunnel_name, use_srclabel=True)   #<redacted-ip> not <redacted-ip> testbed reachability issue with tunnel as source so.. reached tgb datapath ip
        self.step.genInfo("Wait for 30 secs.")
        time.sleep(30)
        self.ipsla_state_expected = "Up"
        self.checkIPSLAState()

        self.step.genInfo("Disabling Boost and verify IPSLA flows")
        self.spsession.execute("internal set modify - /cn/tunneld/system/config/iph_compression value bool false")
        boost_response = self.spsession.execute("internal q i s /cn/tunneld/system/config")
        boot_check = re.search(".*config/iph_compression.*false", boost_response)
        assert_true(boot_check, "Boost is not disabled")
        self.step.genInfo(f"Boost is disabled{boot_check.group()}")
        time.sleep(10)
        self.step.genInfo("Verify IPSLA flows after disabling Boost")
        flow_details = self.getFlowDetailRestByIPOthers(col=26, val="icmp", ips=[self.tb_para['SP1_APPIP'],self.remote_ip],other_app="no")
        assert_equal(flow_details['Optimization']['Optimization']['TCP Acceleration Configured'], "No")
        assert_equal(flow_details['Optimization']['Optimization']['Header Compression'], "No")
        assert_equal(flow_details['Optimization']['Optimization']['Payload Compression'], "No")
        assert_equal(flow_details['General']['Route']['Priority in Map'], "0")

    def tearDown(self):
        self.step.genStep('Restore all settings.')
        self.upInterface()
        self.deleteIPSLARule()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.delNewLabel()