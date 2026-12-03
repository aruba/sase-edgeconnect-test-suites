import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

BASE_VERSION = os.environ['BASE_VXOA_BRANCH']

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test46_ospf_bgp_route_map_enhancement,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_2_10_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0419') + "_95007"), reason='Test disabled for this version')
]
class test46_ospf_bgp_route_map_enhancement(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: vasundhara
    Features: OSPF and BGP Route Map Enhancements


    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version = os.environ['VXOA_BRANCH']
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(
            sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.vrs_name = []
        self.sps_name = []
        self.tgs_name = []
        
    def test46_ospf_bgp_route_map_enhancement(self):
        self.sps_name = ['ecva1','ecva2']
        self.vrs_name = ['VR3',"VR2","VR9"]
        self.init()
        self.vrs = createSpecificVRInfo(self.vrs_name)


        self.step.genStep( "Verify in VR3 about the communities by show ip bgp command")
        res = self.vrs[0]['vr_sess'].execute(("show ip bgp " + lab_credentials.get('ip_1992')))
        assert_true("Community: 200:400" in res)

        self.step.genStep("Verify the restricted subnet is shared to vr3. ")
        self.vrs[0]['vr_sess'].execute("terminal length 0")
        res = self.vrs[0]['vr_sess'].execute("show ip bgp")
        assert_false((lab_credentials.get('ip_2951')) in res)

        self.step.genStep("Verify whether routes of vr2 are learnt on vr9 ")
        self.vrs[2]['vr_sess'].execute("terminal length 0")
        res = self.vrs[2]['vr_sess'].execute("show ip bgp")
        assert_true((lab_credentials.get('ip_2934') + "/24") in res)


    def tearDown(self):
        pass
