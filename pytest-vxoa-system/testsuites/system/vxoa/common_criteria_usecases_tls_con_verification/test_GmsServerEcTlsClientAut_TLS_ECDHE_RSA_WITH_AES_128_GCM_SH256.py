import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials


pytestmark = [
    pytest.mark.cc_ECTLSClientAut,
    pytest.mark.cc_GmsTLSServerAut,
    pytest.mark.test_GmsServerEcTlsClientAut_TLS_ECDHE_RSA_WITH_AES_128_GCM_SH256
]
class test_GmsServerEcTlsClientAut_TLS_ECDHE_RSA_WITH_AES_128_GCM_SH256(SystemVxoaCCTlsConnectionVerificationTemp, TestCase):
    """
    Verify Client connection with this algorithm TLS_ECDHE_RSA_WITH_AES_128_GCM_SH256
    openssl s_client -connect <Orch IP>:443 -cipher ECDHE-RSA-AES128-GCM-SHA256 from appliance cli
    verify TLS connection is successfully established
    author: Natasha
    """
    def init(self):
        self.remote_host = self.tb_para.testbed['parameters']['ECVA-MGMT0']
        self.client = 'admin'
        self.remote_password = lab_credentials.get('lab_password')
        self.hostname = self.tb_para.testbed['components']['SQA-AUTO8-ORCHESTRATOR']["mgmt_addr"]
        self.port = '443'
        self.cipher = 'ECDHE-RSA-AES128-GCM-SHA256'
        self.expected_tls_info = {
            "Cipher": self.cipher+'\r',
            "TLS Version": "TLSv1.2\r"
        }

    def test_GmsServerEcTlsClientAut_TLS_ECDHE_RSA_WITH_AES_128_GCM_SH256(self):
        self.init()
        self.run_openssl_command(self.remote_host, self.client, self.remote_password, self.hostname, self.port, self.cipher)





