import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp

pytestmark = [
    pytest.mark.dhcp_relay_with_suboptions,
    pytest.mark.test_00_dhcp_relay_suboptions_setup
]
class Test00DhcpRelaySuboptionsSetup(SystemVxoaDhcpRelayPerVrfTemp, TestCase):
    """
    Steps:
        1.Enable VRF
        2.Add segments
        3.Add Overlay
        4.Apply Overlay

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
        self.segment=self.drive_data['segment_used']
        self.gmsrest = GmsRest()
        self.sps = ApMgmGlobals.getallAppliance()
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.client_tg_hostname = self.drive_data['client_tg'][0]

    def test_00_dhcp_relay_suboptions_setup(self):
            self.enable_vrf()
            self.add_segments(self.segment)
            self.createBIO()
            self.applyBIO()
