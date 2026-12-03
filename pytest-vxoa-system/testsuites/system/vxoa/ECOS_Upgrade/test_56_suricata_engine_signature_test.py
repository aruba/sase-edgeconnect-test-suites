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
    pytest.mark.test56_suricata_engine_signature_test,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_4_7_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0438') + "_100297"), reason='Test disabled for this version')
]
class test56_suricata_engine_signature_test(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the feature suricata_engine_signature_test.
    author: bharath
    Features: suricata_engine_signature_test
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

    def test56_suricata_engine_signature_test(self):
        self.sps_name = ['ecva1','ecva2','ecvc1']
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

        applianceCliToShell(self.allspsessions[0])
        output = self.allspsessions[0].execute("suricata -V")
        assert_true("Suricata version 6.0.20" in output)
        applianceShellToCli(self.allspsessions[0])


        self.step.genStep("Check for the IDS Only on ECVA2")
        output = self.allspsessions[1].execute("show idps status")
        data = {}
        for line in output.splitlines():
            line = line.strip()
            if ":" in line:
                key, value = line.split(":", 1)
                data[key.strip()] = value.strip()

        assert_true(data["Enabled"] == "Yes")
        assert_true(data["Mode"] == "ids")
        assert_true(data["Licensed"] == "Yes")
        assert_true(data["License type"] == "adv_sec_unlimited")
        assert_true(data["Status of IDPS Engine"] == "Ready" or data["Status of IDPS Engine"] == "Init")

        applianceCliToShell(self.allspsessions[1])
        output = self.allspsessions[1].execute("suricata -V")
        assert_true("Suricata version 6.0.20" in output)
        applianceShellToCli(self.allspsessions[1])

        self.step.genStep("Check for the IPS informant mode on ECVC1")
        output = self.allspsessions[2].execute("show idps status")
        data = {}
        for line in output.splitlines():
            line = line.strip()
            if ":" in line:
                key, value = line.split(":", 1)
                data[key.strip()] = value.strip()

        assert_true(data["Enabled"] == "Yes")
        assert_true(data["Mode"] == "ips_lookaside")
        assert_true(data["Licensed"] == "Yes")
        assert_true(data["License type"] == "adv_sec_standard")
        assert_true(data["Status of IDPS Engine"] == "Ready" or data["Status of IDPS Engine"] == "Init")

        applianceCliToShell(self.allspsessions[2])
        output = self.allspsessions[2].execute("suricata -V")
        assert_true("Suricata version 6.0.20" in output)
        applianceShellToCli(self.allspsessions[2])

        output  = getGmsRestSession(GmsRestURL.IDS_SIGNATURES_SIGNATURE_FAMILY % "5.x")
        assert_true(output[0]['signature_family'] == '5.x')

    def tearDown(self):
        pass