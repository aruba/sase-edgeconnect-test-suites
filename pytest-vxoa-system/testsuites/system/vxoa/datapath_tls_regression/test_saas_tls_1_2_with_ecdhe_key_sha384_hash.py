import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression,
    pytest.mark.test_saas_tls_1_2_with_ecdhe_key_sha384_hash
]
class TestSaaSTLS12WithECDHEKeySHA384Hash(SystemVxoaTLSTrafficTemp, TestCase):
    """
    vxoa-3785:SaaS Optimization:TLS 1.2 with ECDHE Key Exchange:SHA384 Hash:Should work and SSL Traffic should be optimized

    author: xkong
    """
    def init(self):
        #1024,2048
        self.numbit = self.drive_data['numbit'][0]
        #protocol_version,SSLv3,TLS1,TLS1.1,TLS1.2
        self.tlsVersion = self.drive_data['protocol_version'][3]
        #key_exchanges,rsa,dh,dhe,ecdhe
        self.key_exchange = self.drive_data['key_exchanges'][3]
        #digests_hash,md5,sha1,sha2,sha256,sha384,sha512
        self.hash = self.drive_data['digests_hash'][4]
        #cipher_algorithm,aes128,aes256,rc4,3des
        self.cipher_algorithm = self.drive_data['cipher_algorithm'][1]

        #Config cipher suite for server
        #SSLv3 	all SSL version 3.0 ciphers
        #TLSv1 	all TLS version 1.0 ciphers
        self.server_cipher_suite = self.drive_data['server_cipher_suite_tls12_ecdhe_sha384'][0]

        self.isSaaSOptimization = True

    def test_SaaSTLS12WithECDHEKeySHA384Hash(self):
        self.systemVxoaTLSTrafficTemp()
