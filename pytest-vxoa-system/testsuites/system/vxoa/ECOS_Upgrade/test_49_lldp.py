import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


BASE_VERSION = os.environ['BASE_VXOA_BRANCH']


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test49_lldp,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_3_4_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0425') + "_96694"), reason='Test disabled for this version')
]
class test49_lldp(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: vasundhara
    Features: LLDP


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

    def test49_lldp(self):
        self.sps_name = ['ecva2']
        self.vrs_name = ['VR3']
        self.init()
        self.step.genStep('Verify with “show lldp neighbor” in ecva2 CLI.')
        self.allspsessions[0].execute("cli")
        self.allspsessions[0].execute("en")
        self.allspsessions[0].execute("config t")
        result = self.allspsessions[0].execute("show lldp neighbor")
        assert_true("eupval-VR3" in result)


    def tearDown(self):
        pass
