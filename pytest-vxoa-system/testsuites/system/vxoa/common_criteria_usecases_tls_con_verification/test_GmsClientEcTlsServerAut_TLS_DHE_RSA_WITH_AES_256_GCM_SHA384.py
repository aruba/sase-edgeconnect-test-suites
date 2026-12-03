import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.cc_ECTLSServerAut,
    pytest.mark.cc_GMSTLClientAut,
    pytest.mark.test_GmsClientEcTlsServerAut_TLS_DHE_RSA_WITH_AES_256_GCM_SHA384
]
class test_GmsClientEcTlsServerAut_TLS_DHE_RSA_WITH_AES_256_GCM_SHA384(SystemVxoaCCTlsConnectionVerificationTemp, TestCase):
    """
    Verify Client connection with this algorithm TLS_DHE_RSA_WITH_AES_256_GCM_SHA384
    openssl s_client -connect <EC IP>:443 -cipher  DHE-RSA-AES256-GCM-SHA384 from Orch cli
    verify TLS connection is successfully established
    author: Natasha
    """
    def init(self):
        self.remote_host = self.tb_para.testbed['components']['SQA-AUTO8-ORCHESTRATOR']["mgmt_addr"]
        self.client = 'admin'
        self.remote_password = self.tb_para.testbed['components']['SQA-AUTO8-ORCHESTRATOR']["password"]
        self.hostname = self.tb_para.testbed['parameters']['ECVA-MGMT0']
        self.port = '443'
        self.cipher = 'DHE-RSA-AES256-GCM-SHA384'
        self.expected_tls_info = {
            "Cipher": self.cipher+'\r',
            "TLS Version": "TLSv1.2\r"
        }

    def test_GmsClientEcTlsServerAut_TLS_DHE_RSA_WITH_AES_256_GCM_SHA384(self):
        self.init()
        self.run_openssl_command(self.remote_host, self.client, self.remote_password, self.hostname, self.port, self.cipher,appliance=False)





