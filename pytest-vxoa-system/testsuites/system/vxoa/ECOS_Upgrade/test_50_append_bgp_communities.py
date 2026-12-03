import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


BASE_VERSION = os.environ['BASE_VXOA_BRANCH']


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test50_append_bgp_communities,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_3_4_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0425') + "_96694"), reason='Test disabled for this version')
]
class test50_append_bgp_communities(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: vasundhara
    Features: Append BGP Communities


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

    def test50_append_bgp_communities(self):
        self.sps_name = ['ecva2']
        self.vrs_name = ['VR3']
        self.init()
        self.step.genStep('verify in VR3 whether the configured 6 communities are showing.')
        result = self.vrs[0]['vr_sess'].execute(("show ip bgp " + lab_credentials.get('ip_1990')))
        assert_true("Community: 200:400 201:301 202:302 203:303 204:304 205:305" in result)



    def tearDown(self):
        pass
