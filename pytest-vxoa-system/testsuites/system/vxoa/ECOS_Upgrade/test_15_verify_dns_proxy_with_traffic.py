import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test15_verify_dns_proxy_with_traffic
]
class Test15verifydnsproxywithtraffic(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: Verify DNS proxy on Tga --- ecva1, on TGA1 the nameserver is pointed to IP of ecva1

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test15_verify_dns_proxy_with_traffic(self):
        self.sps_name = ['ecva1']
        self.tgs_name = ['TGA1']
        self.init()
        self.step.genStep('Verify DNS proxy on Tga --- ecva1')
        self.verify_dns_proxy_with_traffic(sp=self.sps[0], session=self.tgs[0]['tgsess'])

    def tearDown(self):
       pass