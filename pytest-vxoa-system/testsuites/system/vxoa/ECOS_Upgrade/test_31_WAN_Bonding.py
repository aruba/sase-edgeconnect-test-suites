import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test31_WAN_Bonding
]
class Test31WANBonding(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features:  WAN Bonding config on overlay.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test31_WAN_Bonding(self):
        """
        WAN Bonding (HA, HQ, HT and HE and Custom)
        """
        self.sps_name = ['ecvd1']
        self.init()
        state = self.allspsessions[0].execute("show overlay IPSECTest1")
        assert_true("high-quality" in state, "exp bonding policy not found")

        state = self.allspsessions[0].execute("show overlay D1C2_RegHnS")
        assert_true("high-efficiency" in state, "exp bonding policy not found")

        state = self.allspsessions[0].execute("show overlay TEST3")
        assert_true("high-availability" in state, "exp bonding policy not found")

        state = self.allspsessions[0].execute("show overlay DefaultOverlay")
        assert_true("high-throughput" in state, "exp bonding policy not found")

    def tearDown(self):
       pass