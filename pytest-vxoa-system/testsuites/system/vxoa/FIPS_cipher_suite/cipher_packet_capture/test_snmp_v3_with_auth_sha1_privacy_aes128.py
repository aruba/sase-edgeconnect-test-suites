import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.FIPS_cyphersuite_snmpv3_pcap,
    pytest.mark.skip()
]
class TestSNMPV3WithAuthSHA1PrivacyAES128(FIPSSystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3575:SNMPv3 user1 with SHA1 Authentication and AES128 Encryption should work with packet capture
    author: srath
    """
    def init(self):
        self.auth_type = self.drive_data ['auth_type'][0]
        self.pri_type = self.drive_data ['pri_type'][0]
        self.auth_pw = self.drive_data ['auth_pw'][0]
        self.pri_pw = self.drive_data ['pri_pw'][0]
        self.userName = self.drive_data['userName'][0]
        self.snmpTrapRec = self.drive_data['snmpTrapRec']
        #Config SNMP v3 user,the password should be encrypted
        self.auth_pw_encipher = self.drive_data['auth_lab_pw'][0]
        self.pri_pw_encipher = self.drive_data['pri_lab_pw'][0]
        snmp_packet_capture = self.drive_data['snmpPacketCapture']
        self.app_name = snmp_packet_capture[0]
        self.app_ip = snmp_packet_capture[1]
        self.tg_name = snmp_packet_capture[2]
        self.int = snmp_packet_capture[3]
        self.port1 = snmp_packet_capture[4]
        self.port2 = snmp_packet_capture[5]
        self.skip_errors = True

    def test_SNMPV3WithAuthSHA1PrivacyAES128(self):
        self.addSNMPV3User()
        self.step.genInfo("SNMP set operation")
        self.capture_packet(appliance_name=self.app_name, interface=self.int, port=self.port1, file="fips_snmpv3_set.pcap")
        self.snmp_v3_set()
        self.stop_capture_packet()
        #self.move_file_from_app_to_tg(tg_name=self.tg_name, app_ip=self.app_ip, app_username='admin', app_passwd='<redacted>',filename="fips_snmpv3_set.pcap")

        self.step.genInfo("SNMP get operation")
        self.capture_packet(appliance_name=self.app_name, interface=self.int, port=self.port1, file="fips_snmpv3_get.pcap")
        self.snmp_v3_get()
        self.stop_capture_packet()
        #self.move_file_from_app_to_tg(tg_name=self.tg_name, app_ip=self.app_ip, app_username='admin', app_passwd='<redacted>',filename="fips_snmpv3_get.pcap")

        self.step.genInfo("SNMP walk operation")
        self.capture_packet(appliance_name=self.app_name, interface=self.int, port=self.port1, file="fips_snmpv3_walk.pcap")
        self.snmp_v3_walk()
        self.stop_capture_packet()
        #self.move_file_from_app_to_tg(tg_name=self.tg_name, app_ip=self.app_ip, app_username='admin', app_passwd='<redacted>',filename="fips_snmpv3_walk.pcap")

        self.step.genInfo("Following SNMP packet capture files are generated")
        self.step.genInfo("fips_snmpv3_set.pcap")
        self.step.genInfo("fips_snmpv3_get.pcap")
        self.step.genInfo("fips_snmpv3_walk.pcap")