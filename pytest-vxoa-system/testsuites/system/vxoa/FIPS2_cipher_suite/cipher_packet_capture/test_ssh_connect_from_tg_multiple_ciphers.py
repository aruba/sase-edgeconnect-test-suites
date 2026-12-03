import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.FIPS_cyphersuite_ssh_pcap_fips2
]
class TestSshConnectFromVmNonDefaultCipher(FIPSSystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58471: Testcase to verify ssh connectivity from TG with multiple ciphers
    author: mchavda
    """

    def init(self):
        ssh_packet_capture = self.drive_data['sshPacketCapture']
        self.app_name = ssh_packet_capture[0]
        self.app_ip = ssh_packet_capture[1]
        self.tg_name = ssh_packet_capture[2]
        self.int = ssh_packet_capture[3]
        self.port = ssh_packet_capture[4]

    def test_ssh_connect_from_tg_multiple_ciphers(self):
        self.capture_packet(appliance_name=self.app_name, interface=self.int, port=self.port, file="fips_ssh_aes256-ctr.pcap")
        self.sshLogInToAppliance(self.src_sess1, self.sp1, cipher=self.cipher_ctr[0], hash_alog=self.default_macs[0])
        self.sshLogOutToAppliance(self.src_sess1)
        self.stop_capture_packet()
        #self.move_file_from_app_to_tg(tg_name=self.tg_name, app_ip=self.app_ip, app_username='admin', app_passwd='<redacted>', filename="fips_ssh_aes256-ctr.pcap")

        self.capture_packet(appliance_name=self.app_name, interface=self.int, port=self.port, file="fips_ssh_aes192-ctr.pcap")
        self.sshLogInToAppliance(self.src_sess1, self.sp1, cipher=self.cipher_ctr[1], hash_alog=self.default_macs[0])
        self.sshLogOutToAppliance(self.src_sess1)
        self.stop_capture_packet()
        #self.move_file_from_app_to_tg(tg_name=self.tg_name, app_ip=self.app_ip, app_username='admin', app_passwd='<redacted>', filename="fips_ssh_aes192-ctr.pcap")

        self.capture_packet(appliance_name=self.app_name, interface=self.int, port=self.port, file="fips_ssh_aes128-ctr.pcap")
        self.sshLogInToAppliance(self.src_sess1, self.sp1, cipher=self.cipher_ctr[2], hash_alog=self.default_macs[0])
        self.sshLogOutToAppliance(self.src_sess1)
        self.stop_capture_packet()
        #self.move_file_from_app_to_tg(tg_name=self.tg_name, app_ip=self.app_ip, app_username='admin', app_passwd='<redacted>', filename="fips_ssh_aes128-ctr.pcap")

        self.step.genInfo("Following SSH packet capture files are generated")
        self.step.genInfo("fips_ssh_aes256-ctr.pcap")
        self.step.genInfo("fips_ssh_aes192-ctr.pcap")
        self.step.genInfo("fips_ssh_aes128-ctr.pcap")