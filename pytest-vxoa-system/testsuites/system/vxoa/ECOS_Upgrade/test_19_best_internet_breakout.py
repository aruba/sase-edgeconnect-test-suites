import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test19_best_internet_breakout
]
class Test19bestinternetbreakout(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: Best Internet Link choice.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test19_best_internet_breakout(self):
        self.sps_name = ['ecve1']
        self.tgs_name = ['TGE1']
        self.init()
        self.step.genStep('Best Internet Link choice')
        self.sendallTraffic(src_ip=self.tb_params['TGE1-ETH1'], dst_type='internet', src='TGE1', internet_ip=(lab_credentials.get('ip_0385')))
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': 'DefaultOverlay'
             },
            {'section': 'Internet',
             'sub_section': 'Internet',
             'flow_field': 'Best internet link choice reason',
             'value': '(0x1):MOS'
             }
        ]
        logger.info(expected_flow_details)
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TGE1-ETH1'], dst_ip=(lab_credentials.get('ip_0385')), port="0", sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))
        self.validate_ping_traffic()
        self.abortTraffic(only_source=True)

    def tearDown(self):
       pass