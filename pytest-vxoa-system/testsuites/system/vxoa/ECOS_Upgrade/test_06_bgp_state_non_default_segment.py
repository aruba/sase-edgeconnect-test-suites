import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test06_bgp_state_non_default_segment
]
class Test06bgpstatenondefaultsegment(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: LAN BGP with non-default segment on ecvd1

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test06_bgp_state_non_default_segment(self):
        self.sps_name = ['ecvd1']
        self.vrs_name = ['VR7']
        self.init()
        self.step.genStep('LAN BGP with non-default segment on ecvd1')
        self.verify_bgp_state(sp=self.sps[0], session=self.allspsessions[0], nbr_ip=(lab_credentials.get('ip_2002')),
                              vr_sess=self.vrs[0]['vr_sess'],
                              local_ip=(lab_credentials.get('ip_2001')), inbound_denied_ip=(lab_credentials.get('ip_3061')), advertised_nw=(lab_credentials.get('ip_2000')))

    def tearDown(self):
       pass