import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test24_ssl_optimization
]
class Test24ssloptimization(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: SSL Optimization

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test24_ssl_optimization(self):
        """
        copied the cert to appliances, confiured optimization policies
        """
        self.sps_name = ['ecve1', 'ecvb2']
        self.tgs_name = ['TGE1', 'TGB3']
        self.init()
        self.step.genStep('SSL Optimization')
        try:
            self.tgs[0]['tgsess'].execute("killall openssl")
            self.tgs[1]['tgsess'].execute("killall openssl")
            self.tgs[0]['tgsess'].execute(
                'openssl s_server -cert csr.pem -key key.pem -accept 443 -cipher ECDHE-RSA-AES256-GCM-SHA384 -msg -tls1_2',
                timeout=10)
            self.tgs[1]['tgsess'].execute(
                ('openssl s_client -connect ' + lab_credentials.get('ip_2005') + ':443 -msg -CAfile csr.pem -tls1_2'), timeout=10)
            time.sleep(20)
            expected_flow_details = [
                {'section': 'Optimization',
                 'sub_section': 'Optimization',
                 'flow_field': 'TCP Acceleration Status',
                 'value': 'Yes'
                 },
                {'section': 'Optimization',
                 'sub_section': 'Optimization',
                 'flow_field': 'SSL Acceleration Configured',
                 'value': 'Yes'
                 },
                {'section': 'Optimization',
                 'sub_section': 'Optimization',
                 'flow_field': 'SSL Acceleration Status',
                 'value': 'Yes'
                 }
            ]

            # verfiy flow details
            logger.info(expected_flow_details)
            assert_true(
                self.verifyFlowDetail(src_ip=self.tb_params['TGE1-ETH1'], dst_ip=self.tb_params['TGB3-ETH1'],
                                      port="443",
                                      sp=self.sps[0],
                                      multiple_details=True,
                                      expected_flow_details=expected_flow_details))
        except Exception:
            raise
        finally:
            self.tgs[0]['tgsess'].execute("killall openssl")
            self.tgs[1]['tgsess'].execute("killall openssl")

    def tearDown(self):
       pass