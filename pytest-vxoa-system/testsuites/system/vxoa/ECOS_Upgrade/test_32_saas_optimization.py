import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test32_saas_optimization
]
class Test32saasoptimization(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features:  SaaS Optimization of Adobe and verify the flow detials.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test32_saas_optimization(self):

        """
        SaaS Optimization Adobe
        """
        self.sps_name = ['ecva2', 'ecvc1']
        self.tgs_name = ['TGA2']
        self.application = 'adobe.com'
        self.init()
        self.dst_ip = src_ip = self.tb_params['TGC1-ETH1']
        # self.tgs[0]['tgsess'].execute('curl https://adobe.com')
        self.sendsslTraffic(tg=self.tgs[0]['tgsess'], domain=self.application)
        time.sleep(5)
        expected_flow_details = [
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
             'value': 'Yes'},
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TGA2-ETH1'], dst_domain=self.application, sp=self.sps[0],
                                  port=443,
                                  multiple_details=True, expected_flow_details=expected_flow_details,
                                  ended_flow=True, end_time='5m'))

        # expected_flow_details = [
        #     {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
        #      'value': 'Yes'},
        #     {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
        #      'value': 'Yes'}]
        # assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TGA2-ETH1'], dst_domain=self.application, sp=self.sps[1], port=443,
        #                                   multiple_details=True, expected_flow_details=expected_flow_details,
        #                                   ended_flow=True, end_time='5m'))

    def tearDown(self):
       pass