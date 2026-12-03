import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression,
    pytest.mark.test_sslv3_with_dhe_key_sha1_hash,
    pytest.mark.skip()
]
class TestSSLv3WithDHEKeySHA1Hash(SystemVxoaTLSTrafficTemp, TestCase):
    """
    vxoa-3757:SSLv3 with DHE Key Exhange: SHA1 Hash: Should Work and SSL Traffic Should be Optimized

    author: xkong
    """
    def init(self):
        #1024,2048
        self.numbit = self.drive_data['numbit'][0]
        #protocol_version,SSLv3,TLS1,TLS1.1,TLS1.2
        self.tlsVersion = self.drive_data['protocol_version'][0]
        #key_exchanges,rsa,dh,dhe,ecdhe
        self.key_exchange = self.drive_data['key_exchanges'][2]
        #digests_hash,md5,sha1,sha2,sha256,sha384,sha512
        self.hash = self.drive_data['digests_hash'][1]
        #cipher_algorithm,aes128,aes256,rc4,3des
        self.cipher_algorithm = self.drive_data['cipher_algorithm'][3]

        #Config cipher suite for server
        #SSLv3 	all SSL version 3.0 ciphers
        #TLSv1 	all TLS version 1.0 ciphers
        self.server_cipher_suite = self.drive_data['server_cipher_suite_edh_sha1'][0]

    def test_SSLv3WithDHEKeySHA1Hash(self):
        self.systemVxoaTLSTrafficTemp()
