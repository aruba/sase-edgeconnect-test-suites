import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_ip_anonymization_temp import SystemVxoaIPAnonymizationTemp

pytestmark = [
    pytest.mark.IP_Anonymization,
    pytest.mark.IP_Anonymization_fw_ids,
    pytest.mark.test_25_IP_anonymization_udp_mask_all_te_1590
]
class test_25_IP_anonymization_udp_mask_all_te_1590(SystemVxoaIPAnonymizationTemp, TestCase):
    """
    Testcase for ip anonymization of udp traffic on firewall logs on syslog server mask all.
    Description:ip anonymization of firewall UDP traffic logs on syslog server mask all.
    Supported Version: <redacted-ip>+
    Config: Log Setting Enable ip anonymization and subnet mask, Configure
            remotereceviers,facility and protocol
    author: jkumar
    Feature: IP Anonymization.
    steps:
    1.Configure and verify log settings and remote receivers.
    2.configure Security policies.
    3.send traffic from tga to tgb.
    4.verify the IP Masking on remote server.

    """
    def setUp(self):
        self.init()
        self.remote_rec = self.remote_rec_1
        self.dst_ip=(lab_credentials.get('ip_0385'))
        self.mask=0
        self.masked_ips=[("0.0.0.0"),("0.0.0.0")]

    def verifyFlow(self):
        self.nat_type = "source-nat"
        self.direction= "outbound"
        self.nat_ip = (lab_credentials.get('ip_2193'))
        self.step.genStep("Verify NAT info")
        details = self.getFlowDetailRest(self.src_tg_eth1_ip, (lab_credentials.get('ip_0385')), '5001', self.sps[0])['NAT']['WAN SNAT']

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.src_tg_eth1_ip))
        assert_equal(details['Original IP'], self.src_tg_eth1_ip)


    def test_25_IP_anonymization_udp_mask_all_te_1590(self):
        self.step.genInfo("starting IP Anonymization with mask:%s" % self.mask)
        self.clearLogs()
        self.config_logsettings_and_remotereceivers(self.remote_rec,mask=self.mask)
        self.verfiy_ip_anonymization_status_on_cli(mask=self.mask)
        self.configureSecpol(action="allow")
        self.udp_traffic_to_ip(src_tgs_name=self.src_tg_name , src_tg_ip=self.src_tg_eth1_ip, dst_ip=self.dst_ip)
        self.verifyFlow()
        self.verify_ip_masking_in_log(session=self.src_tg_sess,masked_ips=self.masked_ips)

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        try:
            self.abortTraffic_and_clearlogs(only_source=True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.removeSecpolrule()
            self.remove_logsettings_and_remotereceivers()







