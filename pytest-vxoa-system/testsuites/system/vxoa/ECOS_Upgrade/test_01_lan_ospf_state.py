import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test01_lan_ospf_state
]
class Test01LanOspfState(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Features: Testing lan_ospf_state.
    Description:after upgrade verify the ospf state on ecva2 with route distribuation on VR/VXOA.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test01_lan_ospf_state(self):
        self.sps_name = ['ecva2']
        self.vrs_name = ['VR3']
        self.init()
        self.step.genStep('LAN ospf with default segment')
        self.verify_ospf_state(sp=self.sps[0],interface='lan2',appliance_nw=(lab_credentials.get('ip_1993')),neighbour_nw=(lab_credentials.get('ip_1904')),vr_sess=self.vrs[0]['vr_sess'])

    def tearDown(self):
       pass