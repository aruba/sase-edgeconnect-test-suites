import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test25_dhcp_failover
]
class Test25dhcpfailover(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: DHCP Failover configured on ECVB1 to ECVB2

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test25_dhcp_failover(self):
        self.sps_name = ['ecvb2', 'ecvb1']
        self.tgs_name = ['TGB1', 'TGB2']
        self.init()
        self.step.genStep('DHCP Failover configured on ECVB1 to ECVB2')
        self.verify_dhcp_failover()

    def tearDown(self):
       pass