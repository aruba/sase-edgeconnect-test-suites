import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

BASE_VERSION = os.environ['BASE_VXOA_BRANCH']
pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test33_acl_groups,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0402') + "_00000"), reason='Test disabled for this version')
]
class Test33AclGroups(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description : Upgrade to Target Release version and verify ACL Address/Service Groups on ecvb2 with traffic.
    Features:  ACL Address/Service Groups.
    Use Address grp and service grp in firewall Security policies and verify the flows accordingly.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.base_vxoa_version = os.environ['BASE_VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test33_acl_groups(self):

        """
        ACL Address/Service Groups
        """
        self.sps_name = ['ecvb2']
        self.tgs_name = ['TGB3']
        #self.application = 'adobe.com'
        self.init()
        self.ports=['1009','1010']
        self.dst_ips= [(lab_credentials.get('ip_1094')),(lab_credentials.get('ip_1365')),(lab_credentials.get('ip_1092')),(lab_credentials.get('ip_1366'))]
        self.step.genInfo("send traffic to hit address grp and service grp and verify the flow according policy action")
        self.tgs[0]['tgsess'].execute('iperf -c %s -p %s' % (self.dst_ips[0],self.ports[0]))
        time.sleep(5)
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action',
             'value': 'Deny'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map',
             'value': '101'}
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TGB3-ETH1'], dst_ip=self.dst_ips[0], sp=self.sps[0],
                                  port=self.ports[0],
                                  multiple_details=True, expected_flow_details=expected_flow_details))

        self.tgs[0]['tgsess'].execute('iperf -c %s -p %s' % (self.dst_ips[2],self.ports[1]))
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action',
             'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map',
             'value': 'default'}
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TGB3-ETH1'], dst_ip=self.dst_ips[2], sp=self.sps[0],
                                          port=self.ports[1],
                                          multiple_details=True, expected_flow_details=expected_flow_details
                                          ))
        self.step.genInfo("send traffic to hit address grp and excluded service grp and verify the flow")
        self.tgs[0]['tgsess'].execute('iperf -c %s -p %s' % (self.dst_ips[1], self.ports[1]))
        time.sleep(5)
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action',
             'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map',
             'value': 'default'}
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TGB3-ETH1'], dst_ip=self.dst_ips[1], sp=self.sps[0],
                                  port=self.ports[1],
                                  multiple_details=True, expected_flow_details=expected_flow_details))

    def tearDown(self):
        pass