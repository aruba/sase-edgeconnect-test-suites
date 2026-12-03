import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test18_hub_spoke_routes
]
class Test18hubspokeroutes(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: Verify post upgrade the LAN/WAN subnets are shared from Spokes to Hub via sp tunnels(Routes).

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test18_hub_spoke_routes(self):
        self.step.genStep(
            'Verify post upgrade the LAN/WAN subnets are shared from Spokes to Hub via sp tunnels(Routes)')
        self.sps_name = ['ecvd1']
        self.init()
        self.verify_subnets_are_shared_from_Spokes_to_Hub()

    def tearDown(self):
       pass