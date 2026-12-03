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

    def test_ssldefaultcipher(self):
        output = self.createsslhandshake(self.src_sess, server=self.app_ip, port=self.port, cipher=None)
        self.verify_pattern(output=output, expected_pattern="CONNECTED")

