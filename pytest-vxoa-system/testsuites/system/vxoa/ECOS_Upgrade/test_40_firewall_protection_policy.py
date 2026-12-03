import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

BASE_VERSION = os.environ['BASE_VXOA_BRANCH']


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test40_firewall_protection_policy,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_2_10_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0419') + "_95007"), reason='Test disabled for this version')
]
class test40_firewall_protection_policy(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: vasundhara
    Features: Firewall Protection policy
    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version = os.environ['VXOA_BRANCH']

        self.tg_names = ['ECOS_UPGRADE_VALIDATION-TGE1']
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.tgsession = self.tgs[0]['tgsess']
        self.tg_mgmt_addr = self.tgs[0]["mgmt_addr"]
        self.vrs_name = []
        self.sps_name = []

    def test40_firewall_protection_policy(self):
        self.sps_name = ['ecve1']
        self.tgs_name = ['TGE1']
        self.init()

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Firewall Protection',
             'flow_field': 'DoS Monitored',
             'value': "Yes"
             },
            {'section': 'AVC/DNS',
             'sub_section': 'ACL Groups',
             'flow_field': 'Dst Address Group',
             'value': "extping,extping2"
             }
        ]
        self.step.genInfo("Verify flow details should contain address group")
        self.tgsession.execute(('ping ' + lab_credentials.get('ip_0383')))
        assert_true(self.verifyFlowDetail(src_ip=(lab_credentials.get('ip_2005')), dst_ip=(lab_credentials.get('ip_0383')), port=None, sp=self.sps[0],
                                          multiple_details=True, expected_flow_details=expected_flow_details))



    def tearDown(self):
        pass
