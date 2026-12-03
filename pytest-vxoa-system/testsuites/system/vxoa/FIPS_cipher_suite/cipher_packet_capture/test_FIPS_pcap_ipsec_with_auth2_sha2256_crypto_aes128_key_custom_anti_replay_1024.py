import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.datapath_FIPS_pcap_ipsec,
    pytest.mark.test_FIPS_pcap_ipsec_with_auth_sha2256_crypto_aes128_key_custom_anti_replay_1024,
    pytest.mark.skip()
]
class TestFIPSpcapIPSecWithAuthSHA2256CryptoAES128KeyCustomAntiReplay1024(SystemVxoaFIPSIPsecTemp, TestCase):
    """
    vxoa-3484:IPSEC Tunnel with Authentication SHA2-256, Encryption AES128, IPSec Key Custom, Anti-Replay 1024
    author: xkong
    """
    def init(self):
        #auth_algorithm =[sha256,sha384,sha1,sha512]
        self.auth_algorithm = self.drive_data['auth_algorithm'][0]
        #crypto_algorithm=[default,aes256,aes128]
        self.crypto_algorithm = self.drive_data['crypto_algorithm'][2]
        #preshare_key=[default,789456123]
        self.preshare_key = self.drive_data['preshare_key'][1]
        #anti_replay=[auto,disable,1024,64]
        self.anti_replay = self.drive_data['anti_replay'][2]
        self.isChangeAuthAlgorithm = True
        self.new_auth_algorithm = self.drive_data['auth_algorithm'][1]

    def test_FIPSpcapIPSecWithAuthSHA2256CryptoAES128KeyCustomAntiReplay1024(self):
        filename=os.path.splitext(os.path.basename(__file__))[0]+".pcap"
        logger.info(os.path.splitext(os.path.basename(__file__))[0]+".pcap")
        self.systemVxoaIPsecTemp(filename=filename)