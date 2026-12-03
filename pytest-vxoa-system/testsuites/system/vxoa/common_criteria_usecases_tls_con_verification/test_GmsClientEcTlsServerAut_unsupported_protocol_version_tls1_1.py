import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.cc_ECTlsServerAut,
    pytest.mark.cc_GMSTLClientAut,
    pytest.mark.test_GmsClientEcTlsServerAut_unsupported_protocol_version_tls1_1
]
class test_GmsClientEcTlsServerAut_unsupported_protocol_version_tls1_1(SystemVxoaCCTlsConnectionVerificationTemp, TestCase):
    """
    Verify TLS Client should not allow access using TLS1.1
    openssl s_client -connect <EC IP>:443 -cipher DHE-RSA-AES256-GCM-SHA384 -tls1_1 from Orch cli
    verify TLS connection is not successfully established
    author: Natasha
    """
    def init(self):
        self.remote_host = self.tb_para.testbed['parameters']['ECVA-MGMT0']
        self.client = 'admin'
        self.remote_password = self.tb_para.testbed['components']['SQA-AUTO8-ORCHESTRATOR']["password"]
        self.hostname = self.tb_para.testbed['components']['SQA-AUTO8-ORCHESTRATOR']["mgmt_addr"]
        self.port = '443'
        self.cipher = 'DHE-RSA-AES128-SHA256'
        self.expected_tls_info = {
            "Cipher": '(NONE)\r',
            "TLS Version": 'TLSv1.1\r'
        }

    def test_GmsClientEcTlsServerAut_unsupported_protocol_version_tls1_1(self):
        self.init()
        self.run_openssl_command(self.remote_host, self.client, self.remote_password, self.hostname, self.port, self.cipher,tls_version='1.1',appliance=False)





