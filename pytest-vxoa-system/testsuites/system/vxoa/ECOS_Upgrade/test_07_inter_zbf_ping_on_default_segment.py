import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test07_inter_zbf_ping_on_default_segment
]
class Test07interzbfpingondefaultsegment(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: inter ZBF ping on defualt to non default segment on ecva2.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test07_inter_zbf_ping_on_default_segment(self):
        self.sps_name = ['ecva2']
        self.init()
        self.step.genStep('inter ZBF ping on defualt to non default segment on ecva2')
        self.verify_inter_zbf_ping_on_default_segment(sp=self.sps[0])

    def tearDown(self):
       pass