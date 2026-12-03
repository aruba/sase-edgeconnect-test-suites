import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test26_dhcp_relay
]
class Test26dhcprelay(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: DHCP Realy,DHCP server configured on TGE1 ,Relay is on ECVB2 lan2 interface Tgb3.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test26_dhcp_relay(self):
        self.sps_name = ['ecvb2']
        self.tgs_name = ['TGB3']
        self.init()
        self.step.genStep('DHCP server configured on TGE1 ,Relay is on ECVB2 lan2 interface Tgb3')
        self.verify_dhcp_realy()

    def tearDown(self):
       pass