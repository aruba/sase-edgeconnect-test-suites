import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test04_vrrp_with_traffic_test
]
class Test04VrrpWithTrafficTest(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: VRRP test with traffic on ecvb1/2

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test04_vrrp_with_traffic_test(self):
        self.sps_name = ['ecvb1', 'ecvb2']
        self.init()
        self.step.genStep('VRRP test with traffic on ecvb1/2')
        self.verify_vrrp_with_traffic_test()

    def tearDown(self):
       pass