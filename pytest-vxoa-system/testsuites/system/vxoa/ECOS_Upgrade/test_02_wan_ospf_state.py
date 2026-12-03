import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test02_wan_ospf_state
]
class Test02WanOspfState(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Features: wan_ospf.
    Description: After upgrade verify WAN OSPF state and route distribuation ecva2 and VR5.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test02_wan_ospf_state(self):
        self.sps_name = ['ecvc2']
        self.vrs_name = ['VR5']
        self.init()
        self.step.genStep('WAN ospf with default segment on ecvc2')
        self.verify_ospf_state(sp=self.sps[0], interface='wan0', appliance_nw=(lab_credentials.get('ip_1997')), neighbour_nw=(lab_credentials.get('ip_1998')),
                               appliance_nw_denied=True, vr_sess=self.vrs[0]['vr_sess'])

    def tearDown(self):
       pass