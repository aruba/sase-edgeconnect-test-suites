import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

BASE_VERSION = os.environ['BASE_VXOA_BRANCH']


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test45_large_scale_nexthop_adajencies,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_2_10_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0419') + "_95007"), reason='Test disabled for this version')
]
class test45_large_scale_nexthop_adajencies(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: vasundhara
    Features: Large Scale Nexthop Adjacencies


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
        
    def test45_large_scale_nexthop_adajencies(self):
        self.sps_name = ['ecvc1']
        self.init()

        self.step.genStep('Validate “show l3 nexthops” command and check for max : 2048.')
        self.allspsessions[0].execute("cli")
        self.allspsessions[0].execute("en")
        result =  self.allspsessions[0].execute("show l3 nexthops")
        assert_true ("max: 2048" in result)

    def tearDown(self):
        pass
