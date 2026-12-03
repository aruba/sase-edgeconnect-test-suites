import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

BASE_VERSION = os.environ['BASE_VXOA_BRANCH']


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test41_avc_attributes,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_2_10_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0419') + "_95007"), reason='Test disabled for this version')
]
class test41_avc_attributes(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: vasundhara
    Features: AVC Attributes
    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version = os.environ['VXOA_BRANCH']
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(
            sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.application_ip = self.drive_data['application_3_ip'][0]
        self.tg_names = ['ECOS_UPGRADE_VALIDATION-TGB2']
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.tgsession = self.tgs[0]['tgsess']
        self.tg_mgmt_addr = self.tgs[0]["mgmt_addr"]
        self.vrs_name = []
        self.sps_name = []

    def test41_avc_attributes(self):
        self.sps_name = ['ecvb1']
        self.tgs_name = ['TGB2']
        self.init()

        self.vxoa_release_version_current = getApplianceVersion(self.spsession[self.sps[0]['name']], "full")
        if compareVersion(self.vxoa_release_version_current, (lab_credentials.get('ip_0444'))):
            expected_flow_details1 = [
                {'section': 'AVC/DNS',
                 'sub_section': 'Application',
                 'flow_field': 'Application',
                 'value': "Icmp_echo (dpi)"
                 }]
        else:
            expected_flow_details1 = [
                {'section': 'AVC/DNS',
                 'sub_section': 'Application',
                 'flow_field': 'Application',
                 'value': "Office365Exchange (address-map)"
                 }]
        self.step.genInfo("Ping outlook.office365.com from tgb2")
        self.tgs[0]['tgsess'].execute("ping %s &" % (self.application_ip))
        time.sleep(20)

        self.step.genInfo("verify in flows if the particalur address-map is used")
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TGB2-ETH1'], dst_ip=self.application_ip,
                                  sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details1))

    def tearDown(self):
        pass
