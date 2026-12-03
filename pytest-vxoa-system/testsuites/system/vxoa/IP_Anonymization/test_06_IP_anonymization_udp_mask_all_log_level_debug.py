import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_ip_anonymization_temp import SystemVxoaIPAnonymizationTemp

pytestmark = [
    pytest.mark.IP_Anonymization,
    pytest.mark.IP_Anonymization_fw_ids,
    pytest.mark.test_06_IP_anonymization_udp_mask_all_log_level_debug
]
class Test06IPAnonymizationUDPMaskAllLogLevelDebug(SystemVxoaIPAnonymizationTemp, TestCase):
    """
    Testcase for ip anonymization of udp firewall traffic logs on syslog server mask all level debug.
    Description:ip anonymization of firewall UDP traffic logs on syslog server mask all level debug.
    Supported Version: <redacted-ip>+
    Config: Log Setting Enable ip anonymization and subnet value to mask, Configure
            remotereceviers,facility and protocol,different log level.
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
        self.dst_ip=self.flow_ips[1]
        self.mask=0
        self.masked_ips=[("0.0.0.0"),("0.0.0.0")]
        self.log_level="Debug"
        self.logging_priority="8"

    def test_06_IP_anonymization_udp_mask_all_log_level_debug(self):
        self.step.genInfo("starting IP Anonymization with mask:%s" % self.mask)
        self.config_logsettings_and_remotereceivers(self.remote_rec,mask=self.mask,log_level=self.log_level)
        self.verfiy_ip_anonymization_status_on_cli(mask=self.mask)
        self.configureSecpol(logging_priority=self.logging_priority,action="allow",ip=self.flow_ips[0])
        self.udp_traffic_to_ip(src_tgs_name=self.src_tg_name , src_tg_ip=self.src_tg_eth1_ip, dst_ip=self.dst_ip)
        self.verify_ip_masking_in_log(session=self.src_tg_sess,masked_ips=self.masked_ips,level=self.log_level)


    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        try:
            self.abortTraffic_and_clearlogs(only_source=True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.removeSecpolrule()
            self.remove_logsettings_and_remotereceivers()







