import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

# minversion = pytest.mark.skipif(
#     os.environ['VXOA_BRANCH']>"<redacted-ip>", reason="lower version"
# )



pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test08_bgp_state
]
class Test08bgpstate(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: LAN BGP over VTI on ecva1

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test08_bgp_state(self):
        self.sps_name = ['ecva1']
        self.vrs_name = ['VR2']
        self.init()
        self.step.genStep('LAN BGP over VTI on ecva1')
        self.verify_bgp_state(sp=self.sps[0], session=self.allspsessions[0], nbr_ip=(lab_credentials.get('ip_2936')),
                              vr_sess=self.vrs[0]['vr_sess'],
                              local_ip=(lab_credentials.get('ip_2937')), inbound_denied_ip=(lab_credentials.get('ip_2914')))

    def tearDown(self):
       pass