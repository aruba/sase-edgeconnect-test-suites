import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

BASE_VERSION = os.environ['BASE_VXOA_BRANCH']


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test44_ips,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_2_10_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0419') + "_95007"), reason='Test disabled for this version')
]
class test44_ips(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: vasundhara
    Features: IPS

    ## ips inline mode supported from 9.4.1 onwards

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

        self.vxoa_signature_family_from = (lab_credentials.get('ip_0430'))

    def test44_ips(self):
        self.sps_name = ['ecvc1','ecva1','ecva2']
        self.init()
        for sp in self.sps:
            appliance_id = str(self.getApplianceID((sp['name'])))
            app_version = getGmsRestSession(GmsRestURL.APPLIANCE_SW_VERSION % (appliance_id, False))
            active_partition = list(filter(lambda x: (x["active"]), app_version))
            current_version = active_partition[0]["build_version"]
            beyond_sign_family = compareVersion(current_version, self.vxoa_signature_family_from)

        self.step.genStep('verify ips performant mode in ecvc1 through cli')
        self.allspsessions[0].execute("cli")
        self.allspsessions[0].execute("en")
        self.allspsessions[0].execute("config t")
        result = self.allspsessions[0].execute("tunbug gv")

        if beyond_sign_family == False :
            assert_true("Mode:                                    ips_lookaside" in result)
        else:
            assert_true("Mode:                                                  ips-performant" in result)

        self.step.genStep('verify ids only mode in ecva2 through cli')
        self.allspsessions[2].execute("cli")
        self.allspsessions[2].execute("en")
        self.allspsessions[2].execute("config t")
        result = self.allspsessions[2].execute("tunbug gv")
        assert_true("Mode:                                    ids" in result)


    def tearDown(self):
        pass
