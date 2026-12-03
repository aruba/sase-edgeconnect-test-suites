import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_ip_anonymization_temp import SystemVxoaIPAnonymizationTemp

pytestmark = [
    pytest.mark.IP_Anonymization,
    pytest.mark.IP_Anonymization_fw_ids,
    pytest.mark.test_08_IP_anonymization_tcp_mask_all_log_level_notice_gms
]
class Test08IPAnonymizationTCPMaskAllLogLevelNoticeGMS(SystemVxoaIPAnonymizationTemp, TestCase):
    """
    Testcase for ip anonymization of  tcp firewall traffic logs on syslog server mask all level notice.
    Description:ip anonymization of firewall TCP traffic logs on syslog server mask all level notice.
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
        self.mask=0
        self.masked_ips=[("0.0.0.0"),("0.0.0.0")]
        self.log_level="Notice"
        self.logging_priority="6"
        self.protocol="TCP"

    def test_08_IP_anonymization_tcp_mask_all_log_level_notice_gms(self):
        self.step.genInfo("starting IP Anonymization with mask:%s" % self.mask)
        # self.config_logsettings_and_remotereceivers(self.remote_rec,mask=self.mask,log_level=self.log_level,
        #                                             protocol=self.protocol,sp=self.sps[1])
        self.config_logging_from_gms(mask=self.mask,log_level=self.log_level)
        self.config_remotereceivers(self.remote_rec, log_level=self.log_level,
                                    sp=self.sps[1])
        time.sleep(10)
        self.verify_logsettings(mask=self.mask, sp=self.sps[1])
        self.verfiy_ip_anonymization_status_on_cli(mask=self.mask,sess=self.allspsessions[1])
        self.configureSecpol(logging_priority=self.logging_priority,sp=self.sps[1],action="deny",ip=self.flow_ips[0])
        self.clearLogs()
        self.sendallTraffic(src=self.dst_tg_name, dst=self.src_tg_name, tcp_ports=self.ports[1:], ping=False,
                            src_ip=self.flow_ips[1], dst_ip=self.flow_ips[0], tcp_traffic_duration=3)
        self.verify_ip_masking_in_log(session=self.src_tg_sess,masked_ips=self.masked_ips,sp=self.sps[1],level=self.log_level)



    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        try:
            self.abortTraffic_and_clearlogs()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.removeSecpolrule(sp=self.sps[1])
            self.remove_logsettings_and_remotereceivers(sp=self.sps[1])

    def config_logging_from_gms(self,mask=24,log_level="Notice"):

        url ="appliance/rest?nePk=%s&url=logging/config" % self.netpk2
        data={
                "min_priority": log_level,
                "threshold_size": 52428800,
                "keep_number": 30,
                "auditlog": "local0",
                "system": "local1",
                "flow": "local2",
                "ids": "local3",
                "mask_enable": True,
                "format_log_enable": True,
                "mask_ipv4": mask,
                "logStatefulWanDrops": False
            }
        postGmsRestSession(url, data)








