import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test05_ospf_state_non_default_segment
]
class Test05ospfstatenondefaultsegment(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: LAN ospf with non-default segment on ecvd1.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test05_ospf_state_non_default_segment(self):
        self.sps_name = ['ecvd1']
        self.init()
        self.step.genStep('LAN ospf with non-default segment on ecvd1')
        self.verify_ospf_state(sp=self.sps[0], segment='blue', interface='lan0')

    def tearDown(self):
       pass