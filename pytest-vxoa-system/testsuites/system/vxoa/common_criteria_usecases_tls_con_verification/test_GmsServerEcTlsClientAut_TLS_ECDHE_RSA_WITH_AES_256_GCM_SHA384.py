import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.cc_ECTLSClientAut,
    pytest.mark.cc_GmsTLSServerAut,
    pytest.mark.test_GmsServerEcTlsClientAut_TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384
]
class test_GmsServerEcTlsClientAut_TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384(SystemVxoaCCTlsConnectionVerificationTemp, TestCase):
    """
    Verify Client connection with this algorithm TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384
    openssl s_client -connect <Orch IP>:443 -cipher ECDHE-RSA-AES256-GCM-SHA384 from appliance cli
    verify TLS connection is successfully established
    author: Natasha
    """
    def init(self):
        self.remote_host = self.tb_para.testbed['parameters']['ECVA-MGMT0']
        self.client = 'admin'
        self.remote_password = lab_credentials.get('lab_password')
        self.hostname = self.tb_para.testbed['components']['SQA-AUTO8-ORCHESTRATOR']["mgmt_addr"]
        self.port = '443'
        self.cipher = 'ECDHE-RSA-AES256-GCM-SHA384'
        self.expected_tls_info = {
            "Cipher": self.cipher+'\r',
            "TLS Version": "TLSv1.2\r"
        }

    def test_GmsServerEcTlsClientAut_TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384(self):
        self.init()
        self.run_openssl_command(self.remote_host, self.client, self.remote_password, self.hostname, self.port, self.cipher)





