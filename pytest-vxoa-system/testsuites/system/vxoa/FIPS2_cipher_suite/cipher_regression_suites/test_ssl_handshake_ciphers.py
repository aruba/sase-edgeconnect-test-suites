import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.FIPS_cyphersuite_sslhandshake_fips2
]
class TestSSLcipher(FIPSSLTemp, TestCase):

    def init(self):
        ssl_packet_capture = self.drive_data['sslPacketCapture']
        self.app_name = ssl_packet_capture[0]
        self.app_ip = ssl_packet_capture[1]
        self.tg_name = ssl_packet_capture[2]
        self.int = ssl_packet_capture[3]
        self.port = ssl_packet_capture[4]
        self.skip_errors = True

    def test_sslhandshakecipher(self):
        output = self.createsslhandshake(self.src_sess, server=self.app_ip, port=self.port, cipher=self.ciphers[0])
        self.verify_cipher(output=output, expected_cipher=self.ciphers[0])

        output = self.createsslhandshake(self.src_sess, server=self.app_ip, port=self.port, cipher=self.ciphers[1])
        self.verify_cipher(output=output, expected_cipher=self.ciphers[1])


