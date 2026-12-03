import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


BASE_VERSION = os.environ['BASE_VXOA_BRANCH']


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test48_lacp,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_2_10_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0419') + "_95007"), reason='Test disabled for this version')
]
class test48_lacp(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: vasundhara
    Features: LACP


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
        self.sub_interfaces = self.drive_data['sub_interfaces']
        self.vlan = self.drive_data['vlan']
        self.peer_ip = self.drive_data['peer_ip']
        self.spsessions = [ApplianceSession(x) for x in self.sps_name]
        self.segment_id = self.drive_data['segment_id']
        self.vxoa_signature_family_from = (lab_credentials.get('ip_0430'))

    def test48_lacp(self):
        self.sps_name = ['ecvd1']
        self.vrs_name = ['VR7']
        self.init()
        for sp in self.sps:
            appliance_id = str(self.getApplianceID((sp['name'])))
            app_version = getGmsRestSession(GmsRestURL.APPLIANCE_SW_VERSION % (appliance_id, False))
            active_partition = list(filter(lambda x: (x["active"]), app_version))
            current_version = active_partition[0]["build_version"]
            beyond_sign_family = compareVersion(current_version, self.vxoa_signature_family_from)


        self.step.genStep('Verify LACP is in UP state')
        res = applianceGetBySp(RestURL.LINK_AGGREGATION_STATE % "blan0", self.sps[0])
        lacp_state = res['summary']['Channel group state']['blan0'][4]['LACP status']
        if beyond_sign_family == False:
            assert_true(lacp_state == "Down") # bug in 9.2.10 - VXOA-69352 got fixed in 9.3.3.x onwards only
        else:
            assert_true(lacp_state == "Up")

    def tearDown(self):
        pass
