import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test03_bgp_state_default_segment
]
class Test03BgpStateDefaultSegment(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: WAN bgp with default segment on ecvc2.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test03_bgp_state_default_segment(self):
        self.sps_name = ['ecva2']
        self.vrs_name = ['VR3']
        self.init()
        self.step.genStep('LAN BGP with default segment')
        self.verify_bgp_state(sp=self.sps[0], session=self.allspsessions[0], nbr_ip=(lab_credentials.get('ip_1903')),
                              local_ip=(lab_credentials.get('ip_1902')),
                              denied_nw=(lab_credentials.get('ip_1993') + '/24'), vr_sess=self.vrs[0]['vr_sess'], advertised_nw=(lab_credentials.get('ip_2200')))

    def tearDown(self):
       pass