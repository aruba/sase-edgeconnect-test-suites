import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.FIPS_cyphersuite_ssh_pcap_9
]
class TestSshNonDefaultCipher(FIPSSystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58475: Testcase to verify ssh connectivity with non default cipher
    author: mchavda
    """

    def init(self):
        ssh_packet_capture = self.drive_data['sshPacketCapture']
        self.app_name = ssh_packet_capture[0]
        self.app_ip = ssh_packet_capture[1]
        self.tg_name = ssh_packet_capture[2]
        self.int = ssh_packet_capture[3]
        self.port = ssh_packet_capture[4]

    def test_ssh_non_default_cipher_config(self):
        file0 = "fips_ssh_" + self.non_default_ciphers[0] + ".pcap"
        file1 = "fips_ssh_" + self.non_default_ciphers[1] + ".pcap"
        file2 = "fips_ssh_" + self.non_default_ciphers[2] + ".pcap"
        file3 = "fips_ssh_" + self.non_default_ciphers[3] + ".pcap"
        file4 = "fips_ssh_" + self.non_default_ciphers[4] + ".pcap"
        file5 = "fips_ssh_" + self.non_default_ciphers[5] + ".pcap"

        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[0]])
        self.capture_packet(appliance_name=self.app_name, interface=self.int, port=self.port, file=file0)
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.stop_capture_packet()
        #self.move_file_from_app_to_tg(tg_name=self.tg_name, app_ip=self.app_ip, app_username='admin', app_passwd='<redacted>', filename=file0)
        self.sshLogOutToAppliance(self.src_sess1)

        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[1]])
        self.capture_packet(appliance_name=self.app_name, interface=self.int, port=self.port, file=file1)
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.stop_capture_packet()
        #self.move_file_from_app_to_tg(tg_name=self.tg_name, app_ip=self.app_ip, app_username='admin', app_passwd='<redacted>', filename=file1)
        self.sshLogOutToAppliance(self.src_sess1)

        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[2]])
        self.capture_packet(appliance_name=self.app_name, interface=self.int, port=self.port, file=file2)
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.stop_capture_packet()
        #self.move_file_from_app_to_tg(tg_name=self.tg_name, app_ip=self.app_ip, app_username='admin', app_passwd='<redacted>', filename=file2)
        self.sshLogOutToAppliance(self.src_sess1)

        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[3]])
        self.capture_packet(appliance_name=self.app_name, interface=self.int, port=self.port, file=file3)
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.stop_capture_packet()
        #self.move_file_from_app_to_tg(tg_name=self.tg_name, app_ip=self.app_ip, app_username='admin', app_passwd='<redacted>', filename=file3)
        self.sshLogOutToAppliance(self.src_sess1)

        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[4]])
        self.capture_packet(appliance_name=self.app_name, interface=self.int, port=self.port, file=file4)
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.stop_capture_packet()
        #self.move_file_from_app_to_tg(tg_name=self.tg_name, app_ip=self.app_ip, app_username='admin', app_passwd='<redacted>', filename=file4)
        self.sshLogOutToAppliance(self.src_sess1)

        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[5]])
        self.capture_packet(appliance_name=self.app_name, interface=self.int, port=self.port, file=file5)
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.stop_capture_packet()
        #self.move_file_from_app_to_tg(tg_name=self.tg_name, app_ip=self.app_ip, app_username='admin', app_passwd='<redacted>', filename=file5)
        self.sshLogOutToAppliance(self.src_sess1)


    def after(self):
        self.sshServerConfig(self.src_sess1, ciphers=self.cipher_ctr)
