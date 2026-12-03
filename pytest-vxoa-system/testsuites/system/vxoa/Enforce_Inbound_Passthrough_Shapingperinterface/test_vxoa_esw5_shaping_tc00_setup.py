import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.esw5,
    pytest.mark.test_vxoa_esw5_shaping_tc00_setup
]
class test_vxoa_esw5_shaping_tc00_setup(esw5_shaping_per_interface_temp, FlowsHelpers,TestCase):
    """
    VXOA-: Setup for ESW5 test cases

    author: Vasundhara

    Catagory/Group:
    Feature: ESW 5
    Supported Version: <redacted-ip>+
    Keywords: Inbound Shaper
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wan_names = ['wan5']
        self.accuracy = random.sample(list(range(0,1000000)),3)
        self.init()
        self.peer_appliance = self.sps[0]
        self.peer_interface_out_bw = 1000000  # Kbps
        self.peer_system_out_bw = 2000000  # Kbps
        self.peer_interface_in_bw = 1000000  # Kbps
        self.peer_system_in_bw = 2000000  # Kbps
        self.peer_license_name = "baseplus"

    def test_vxoa_esw5_shaping_tc00_setup(self):
        self.step.genStep("Configure WAN Shaper Inbound Start.")
        for i,name in enumerate(self.wan_names):
            # Enable shaper
            response = self.spsessions[0].execute('shaper inbound %s enable' % name)
            self.step.genStep('Config %s with: %s' % (name, response))

        self.update_deployment_bw_lic(sp=self.peer_appliance, interface=self.interface, int_in_bw=self.peer_interface_in_bw,
                                      sys_in_bw=self.peer_system_in_bw, int_out_bw=self.peer_interface_out_bw,
                                      sys_out_bw=self.peer_system_out_bw,ec_license=self.peer_license_name,inbound_shaping='enable')

        self.update_deployment_bw_lic(sp=self.test_appliance, interface=self.interface, int_in_bw=self.peer_interface_in_bw,
                                      sys_in_bw=self.peer_system_in_bw, int_out_bw=self.peer_interface_out_bw,
                                      sys_out_bw=self.peer_system_out_bw,ec_license=self.peer_license_name,inbound_shaping='disable')

        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ['1'], "backup": []},
                     'boostTraffic': False,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     "bondingPolicy": 2,
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                        "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,"
                                      "\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO()

        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)
