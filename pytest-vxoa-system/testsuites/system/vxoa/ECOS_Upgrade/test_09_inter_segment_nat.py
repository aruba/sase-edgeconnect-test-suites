import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test09_inter_segment_nat
]
class Test09intersegmentnat(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: Intersegment NAT Tga2 --- ecva2 --- ecvd1 --- Tgd1.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test09_inter_segment_nat(self):
        self.sps_name = ['ecva2']
        self.init()
        self.step.genStep('Intersegment NAT Tga2 --- ecva2 --- ecvd1 --- Tgd1')
        self.verify_inter_segment_nat(sp=self.sps[0])

    def tearDown(self):
       pass