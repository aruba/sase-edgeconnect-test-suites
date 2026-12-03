import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

BASE_VERSION = os.environ['BASE_VXOA_BRANCH']
pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test34_ZBF_Override_for_Control_Traffic_using_Built_in_Policy,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0402') + "_00000"), reason='Test disabled for this version')
]
class test34ZBFoverrideforControlTrafficusingBuiltinPolicy(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description : Upgrade to Target Release version and verify ZBF Override for Control Traffic using Built-in Policy.
    Features:  ZBF Override for Control Traffic using Built-in Policy

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.base_vxoa_version = os.environ['BASE_VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test34_ZBF_Override_for_Control_Traffic_using_Built_in_Policy(self):
        """
        ZBF Override for Control Traffic using Built-in Policy
        """
        self.sps_name = ['ecvb2']
        #self.tgs_name = ['TGB3']
        #self.application = 'adobe.com'
        self.init()
        self.ports=['443']
        self.dst_ips= [(lab_credentials.get('ip_2615'))]
        self.step.genInfo("generate control trffic by changing the cloud portal host to ip back to url and test override of zbf policy")
        # self.tgs[0]['tgsess'].execute('wget http://%s' % self.dst_ips[0])
        self.config_portal_on_appliance(portal_host=self.dst_ips[0])
        time.sleep(40)
        self.config_portal_on_appliance()
        time.sleep(150)
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action',
             'value': 'Allow: ZBF Exempted Builtin Policy'}

        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['ECVB2-LAN2'], dst_ip=self.dst_ips[0], sp=self.sps[0],
                                  port=self.ports[0],ended_flow=True,end_time='5m',
                                  multiple_details=True, expected_flow_details=expected_flow_details))




    def tearDown(self):
        self.config_portal_on_appliance()

    def config_portal_on_appliance(self,portal_host='portal.example.com'):
        try:
            self.step.genStep("config_portal_details_on_appliance")
            portal_init_data = {
                "primaryIp": portal_host,
                "primaryPort": 443,
                "helpEnabled": False
            }
            time.sleep(50)
            appliancePostBySp(RestURL.SPPORTAL_CONFIG, portal_init_data, self.sps[0])
        except Exception as error:
            logger.info(error)
            raise