import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test21_shaper_config
]
class Test21shaperconfig(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: Verify Shaper config after upgrade.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test21_shaper_config(self):
        self.sps_name = ['ecva1']
        self.init()
        self.step.genInfo("verify Shaper config")
        inbound_shaper = 'UNUSED                  10  10.00         5'
        inbound_shaper1 = 'UNUSED1                  9  90.00         9'
        outbound_shaper = 'UNUSED9                  9  90.00        10'
        state = self.allspsessions[0].execute("show shaper")
        assert_true(inbound_shaper in state, "inbound shaper  not found")
        assert_true(inbound_shaper1 in state, "inbound shaper1  not found")
        assert_true(outbound_shaper in state, "outbound shaper  not found")

    def tearDown(self):
       pass