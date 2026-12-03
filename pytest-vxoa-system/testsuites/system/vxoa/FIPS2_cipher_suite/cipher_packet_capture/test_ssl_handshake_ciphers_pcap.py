import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.FIPS_cyphersuite_sslhandshake_pcap_fips2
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
        filename = "fips_ssl_handshake_" + self.ciphers[0] + ".pcap"
        self.capture_packet(appliance_name=self.app_name, interface=self.int, port=self.port, file=filename)
        output = self.createsslhandshake(self.src_sess, server=self.app_ip, port=self.port, cipher=self.ciphers[0])
        self.stop_capture_packet()

        filename = "fips_ssl_handshake_" + self.ciphers[1] + ".pcap"
        self.capture_packet(appliance_name=self.app_name, interface=self.int, port=self.port, file=filename)
        output = self.createsslhandshake(self.src_sess, server=self.app_ip, port=self.port, cipher=self.ciphers[1])
        self.stop_capture_packet()


