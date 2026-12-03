import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test12_NAT_of_internet_traffic
]
class Test12NATofinternet_traffic(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: Interface NAT Tge1 ----ecve1 --8.8.8.8.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test12_NAT_of_internet_traffic(self):
        self.sps_name = ['ecve1']
        self.init()
        self.step.genStep(('Interface NAT Tge1 ----ecve1 --' + lab_credentials.get('ip_0385')))
        self.verify_NAT_of_internet_traffic(sp=self.sps[0])

    def tearDown(self):
       pass