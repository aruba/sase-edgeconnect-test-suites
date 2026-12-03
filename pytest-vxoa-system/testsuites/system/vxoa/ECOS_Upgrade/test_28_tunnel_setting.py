import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test28_tunnel_setting
]
class Test28tunnelsetting(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: verify tunnel settingand state after upgrade..

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test28_tunnel_setting(self):
        """
        Veri3fy IPSEC,GRE tunnels are up after upgrade
        """
        self.sps_name = ['ecva1', 'ecva2']
        # self.tgs_name = ['TGE1']
        self.init()
        self.step.genInfo("verify IPSEC Tunnel is up")
        state = self.allspsessions[0].execute("show interfaces tunnel to_eupval-ecvc1_IPSECTest1-IPSECTest1 summary")
        assert_true("Up - Active" in state or 'Up - Idle' in state, 'IPSEC tunnel is not up')
        self.step.genInfo("verify GRE Tunnel is up")
        state = self.allspsessions[1].execute("show interfaces tunnel to_eupval-ecve1_GRETest2-GRETest2 summary")
        assert_true("Up - Active" in state or 'Up - Idle' in state, 'GRE tunnel is not up')

    def tearDown(self):
       pass