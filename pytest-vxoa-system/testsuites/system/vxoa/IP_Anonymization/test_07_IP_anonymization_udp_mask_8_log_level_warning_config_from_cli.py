import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_ip_anonymization_temp import SystemVxoaIPAnonymizationTemp

pytestmark = [
    pytest.mark.IP_Anonymization,
    pytest.mark.IP_Anonymization_fw_ids,
    pytest.mark.test_07_IP_anonymization_udp_mask_8_log_level_warning_config_from_cli
]
class Test07IPAnonymizationUDPMask8LogLevelWarningFromCli(SystemVxoaIPAnonymizationTemp, TestCase):
    """
    Testcase for ip anonymization of udp firewall traffic logs on syslog server mask 8 level warning config from cli.
    Description:ip anonymization of firewall UDP traffic logs on syslog server mask 8 level warning config from cli.
    Supported Version: <redacted-ip>+
    Config: Log Setting Enable ip anonymization and subnet value to mask, Configure
            remotereceviers,facility and protocol,,different log level.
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
        self.mask=8
        self.masked_ips=[(lab_credentials.get('ip_0449')),(lab_credentials.get('ip_0449'))]
        self.log_level="Warning"
        self.logging_priority="5"

    def test_07_IP_anonymization_udp_mask_8_log_level_warning_config_from_cli(self):
        self.step.genInfo("starting IP Anonymization with mask:%s" % self.mask)
        self.config_ip_anonymization_from_cli(mask=self.mask, status="enable", sess=self.allspsessions[1],
                                              level=self.log_level.lower())
        self.config_remotereceivers(self.remote_rec, log_level=self.log_level,
                                                    sp=self.sps[1])
        # time.sleep(10)
        self.verify_logsettings(mask=self.mask,sp=self.sps[1])
        self.verfiy_ip_anonymization_status_on_cli(mask=self.mask,sess=self.allspsessions[1])
        self.configureSecpol(logging_priority=self.logging_priority,sp=self.sps[1],action="allow",ip=self.flow_ips[0])
        self.clearLogs()
        self.sendallTraffic(src=self.dst_tg_name , dst=self.src_tg_name , udp_ports=self.ports[:1], ping=False,
                            src_ip=self.flow_ips[1], dst_ip=self.flow_ips[0])

        # self.udp_traffic_to_ip(src_tgs_name=self.src_tg_name , src_tg_ip=self.src_tg_eth1_ip, dst_ip=self.dst_ip)
        self.verify_ip_masking_in_log(session=self.src_tg_sess,masked_ips=self.masked_ips,sp=self.sps[1],level=self.log_level)


    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        try:
            self.abortTraffic_and_clearlogs(only_source=True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.removeSecpolrule(sp=self.sps[1])
            self.remove_logsettings_and_remotereceivers(sp=self.sps[1])







