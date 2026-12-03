import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from setuptools.dist import assert_string_list

BASE_VERSION = os.environ['BASE_VXOA_BRANCH']


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test55_ips_inline,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_4_7_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0438') + "_100297"), reason='Test disabled for this version')
]
class test55_ips_inline(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the feature ips_inline.
    author: bharath
    Features: ips_inline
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

    def test55_ips_inline(self):
        self.sps_name = ['ecva1']
        self.init()
        self.step.genStep("Check for the IPS Inline")
        output = self.allspsessions[0].execute("show idps status")
        data = {}
        for line in output.splitlines():
            line = line.strip()
            if ":" in line:
                key, value = line.split(":", 1)
                data[key.strip()] = value.strip()

        assert_true(data["Enabled"] == "Yes")
        assert_true(data["Mode"] == "ips_inline")
        assert_true(data["Licensed"] == "Yes")
        assert_true(data["License type"] == "adv_sec_unlimited")
        assert_true(data["Status of IDPS Engine"] == "Ready" or data["Status of IDPS Engine"] == "Init")

    def tearDown(self):
        pass