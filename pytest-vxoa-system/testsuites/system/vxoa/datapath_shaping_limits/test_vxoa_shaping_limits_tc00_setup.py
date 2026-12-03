import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.shaping_limits,
    pytest.mark.test_vxoa_shaping_limits_tc00_setup,
    pytest.mark.shaping_limits_mini
]
class TestShapingLimitsSetup(SystemVxoaShapingLimitsTemp, FlowsHelpers,TestCase):
    """
    VXOA-64229: Setup for Shaping Limits test cases

    author: Nithya Veluswamy

    Catagory/Group:
    Feature: Shaping Limits
    Supported Version: <redacted-ip>+
    Keywords: Inbound Shaper
    """
    def init(self):
        self.peer_appliance = self.sps[0]
        self.peer_interface_out_bw = 1000000  # Kbps
        self.peer_system_out_bw = 2000000  # Kbps
        self.peer_interface_in_bw = 1000000  # Kbps
        self.peer_system_in_bw = 2000000  # Kbps
        self.peer_license_name = "baseplus"

    def test_vxoa_shaping_limits_tc00_setup(self):

        self.update_deployment_bw_lic(sp=self.peer_appliance, interface=self.interface, int_in_bw=self.peer_interface_in_bw,
                                      sys_in_bw=self.peer_system_in_bw, int_out_bw=self.peer_interface_out_bw,
                                      sys_out_bw=self.peer_system_out_bw,ec_license=self.peer_license_name,inbound_shaping='disable')

        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ['1'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                        "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,"
                                      "\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO()

        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)

