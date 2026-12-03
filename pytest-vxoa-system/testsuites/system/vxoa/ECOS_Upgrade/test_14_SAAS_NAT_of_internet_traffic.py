import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

# minversion = pytest.mark.skipif(
#     os.environ['VXOA_BRANCH']>"<redacted-ip>", reason="lower version"
# )



pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test14_SAAS_NAT_of_internet_traffic
]
class Test14SAASNATofinternettraffic(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: Verify SaaS NAT policy configured in ECVB2 works after upgrade

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test14_SAAS_NAT_of_internet_traffic(self):
        self.sps_name = ['ecvb2']
        self.init()
        self.step.genStep('Verify SaaS NAT policy configured in ECVB2 works after upgrade')
        self.verify_SAAS_NAT_of_internet_traffic(sp=self.sps[0])
    def tearDown(self):
       pass