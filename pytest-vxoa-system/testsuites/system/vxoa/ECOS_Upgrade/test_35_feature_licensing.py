import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

BASE_VERSION = os.environ['BASE_VXOA_BRANCH']
pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test35_feature_licensing,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0402') + "_00000"), reason='Test disabled for this version')
]
class test35featurelicensing(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description : Upgrade to Target Release version and verify 38.	Feature Licensing.
    Features:Feature Licensing
   Feature licensing  configured on the portal and verify it on appliance

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.base_vxoa_version = os.environ['BASE_VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test35_feature_licensing(self):
        """
        Feature Licensing
        """
        self.sps_name = ['ecvb2']
        self.init()
        self.step.genInfo("Feature licensing  configured on the portal and verify it on appliance")
        self.verify_feature_license_on_appliance(sp=self.sps[0])

    def tearDown(self):
        pass

    def verify_feature_license_on_appliance(self,sp=None):
        try:
            self.step.genStep("sp_portal license details_on appliance")
            out=applianceGetBySp(RestURL.SPPORTAL_REGISTER, sp)
            self.step.genStep("Feature licensing:%s" % out["license"]["feature"])
            assert_true(out["license"]["feature"]["adv_sec_standard"]["display"]=="Advanced Security Standard")
        except Exception as error:
            logger.info(error)
            raise