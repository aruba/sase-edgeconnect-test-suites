import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

BASE_VERSION = os.environ['BASE_VXOA_BRANCH']
pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test39_ipsec_suitesB,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_2_10_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0419') + "_95007"), reason='Test disabled for this version')
]
class test39_ipsec_suitesB(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: vasundhara
    Features: Ipsec suite B


    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test39_ipsec_suitesB(self):
        self.sps_name = ['ecva1','ecvc1']
        self.init()
        self.step.genInfo("Verify in ipsecB by changing authentication algorithm and encryption algorithm")
        uts="ipsecB"
        uts_id = applianceGetBySp(RestURL.TUNNEL_ALIASES_ID % uts , self.sps[0])
        assert_true('to_eupval-ecvc1_ipsecB-ipsecB' == uts_id[0]['alias'])


    def tearDown(self):
       pass