import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test16_dhcp_server
]
class Test16dhcpserver(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: Verify DHCP server Client and Lease on ECVB1 lan0 interface as server and 2.	Clients are TGB1, TGB2

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test16_dhcp_server(self):
        self.sps_name = ['ecvb1']
        self.tgs_name = ['TGB1', 'TGB2']
        self.init()
        self.step.genStep(
            'Verify DHCP server Client and Lease on ECVB1 lan0 interface as server and 2.	Clients are TGB1, TGB2')
        self.verify_dhcp_server()

    def tearDown(self):
       pass