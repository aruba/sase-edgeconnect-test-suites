import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp

pytestmark = [
    pytest.mark.dhcp_relay_with_suboptions,
    pytest.mark.test_18_dhcp_relay_teardown
]

class Test18DhcpRelayTearDown(SystemVxoaDhcpRelayPerVrfTemp, DhcpHelpers, TestCase):
    """
    Steps:
        1. Remove Overlays
        2. Delete the Segments and Disable Vrf

    author: vikas
    Category/group:DHCP Relay
    Feature: DHCP Relay
    CFD: ESW-110
    Supported version: 9.5.x

    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.tg_names = self.get_tgs(self.tb_components)
        self.tgs_info = createSpecificTgInfos(self.tg_names, params_match_rule='full')
        self.sps = ApMgmGlobals.getallAppliance()
        self.gmsrest = GmsRest()
        self.client_tg_hostname = self.drive_data['client_tg'][0]
        self.dhcp_relay_suboption_init()

    def test_18_dhcp_relay_teardown(self):
        self.step.genStep("Remove Overlays")
        self.removeBIO()
        self.step.genStep("Delete the Segments and Disable Vrf")
        self.delete_segments()
        self.disable_vrf()

    def tearDown(self):
        self.step.genStep("Config Removed Successfully")
