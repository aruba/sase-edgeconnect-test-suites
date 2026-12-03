import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression,
    pytest.mark.test_saas_tls_1_0_with_ecdhe_key_sha1_hash,
    pytest.mark.skip()
]
class TestSaaSTLS10WithECDHEKeySHA1Hash(SystemVxoaTLSTrafficTemp, TestCase):
    """
    vxoa-3786:SaaS Optimization:TLS 1.0 with ECDHE Key Exchange:SHA1 Hash:Should work and SSL Traffic should be optimized

    author: xkong
    """
    def init(self):
        #1024,2048
        self.numbit = self.drive_data['numbit'][0]
        #protocol_version,SSLv3,TLS1,TLS1.1,TLS1.2
        self.tlsVersion = self.drive_data['protocol_version'][1]
        #key_exchanges,rsa,dh,dhe,ecdhe
        self.key_exchange = self.drive_data['key_exchanges'][3]
        #digests_hash,md5,sha1,sha2,sha256,sha384,sha512
        self.hash = self.drive_data['digests_hash'][1]
        #cipher_algorithm,aes128,aes256,rc4,3des
        self.cipher_algorithm = self.drive_data['cipher_algorithm'][1]

        #Config cipher suite for server
        self.server_cipher_suite = self.drive_data['server_cipher_suite_ecdhe_sha1'][0]

        self.isSaaSOptimization = True

    def test_SaaSTLS10WithECDHEKeySHA1Hash(self):
        self.systemVxoaTLSTrafficTemp()
