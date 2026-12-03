import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.platforms_macipdnsassignments,
    pytest.mark.TestConfiguredMacAddress
]
class TestConfiguredMacAddress(TestCase):
    """
    vxoa-2967:Verify DHCP server supplied configurations
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.spa_session = ApplianceSession(ApMgmGlobals.getAppliance()) # Appliance A session

    def test_ConfiguredMacAddress(self):
        """
        Management Settings, like DHCP, license, appliance IP, MAC address are done in initialization phase.
        So just verify the Mac addresses from WebUI and CLI are consistent.
        """
        self.step.genStep('Get MAC address from appliance WebUI.')
        json_data = applianceGet(RestURL.NETWORK_INTERFACES, other_app="no")
        self.step.genInfo(json_data)

        self.step.genStep('Verify configured MAC addresses are consistent between appliance WebUI and CLI.')
        for interface in json_data["ifInfo"]:
            response = self.spa_session.execute('show interfaces %s' % interface["ifname"])
            mac_cli = re.findall(r'HW address:\s*(\S*)', response)[0]
            self.step.genInfo('Interface: %s, WebUI Mac: %s, CLI Mac: %s.' % (interface["ifname"], interface["mac"], mac_cli))
            assert_equal(interface["mac"], mac_cli)
            
    def tearDown(self):
        self.spa_session.close()
