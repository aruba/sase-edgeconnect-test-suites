import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_ip_anonymization_temp import SystemVxoaIPAnonymizationTemp

pytestmark = [
    pytest.mark.IP_Anonymization,
    pytest.mark.IP_Anonymization_fw_ids,
    pytest.mark.test_13_IP_anonymization_udp_mask_16_IDS_events
]
class Test13IPAnonymizationUDPMask16IDPSLog(SystemVxoaIPAnonymizationTemp,SystemVxoaIDSIPSTemp, TestCase):
    """
    Testcase for ip anonymization of IDS Events on syslog server mask 16.
    Description:ip anonymization of IDS Events on syslog server mask 16.
    Supported Version: <redacted-ip>+
    Config: Log Setting Enable ip anonymization and subnet value to mask, Configure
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
        self.mask=16
        self.masked_ips=[(lab_credentials.get('ip_0764')),(lab_credentials.get('ip_0382'))]
        self.log_level="Warning"
        self.logging_priority="5"
        self.protocol="UDP"
        self.action="allow"
        self.apply_signature_profile_to_appliance(profile="Default")
        self.verify_ids_ips_state(mode='ids')
        # self.verify_appliance_signature_profile(profile="Default")


    def test_13_IP_anonymization_udp_mask_16_IDPS_log(self):
        self.step.genInfo("starting IP Anonymization with mask:%s" % self.mask)
        self.config_logsettings_and_remotereceivers(self.remote_rec,mask=self.mask,fac='local3',sp=self.sps[1])
        time.sleep(10)
        self.verify_logsettings(mask=self.mask, sp=self.sps[1])
        self.verfiy_ip_anonymization_status_on_cli(mask=self.mask,sess=self.allspsessions[1])
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", action="inspect")
        self.clearLogs()
        self.generate_ids_traffic(src_tgs_name=self.dst_tg_name,src_tg_ip=self.src_tg_eth1_ip,cmd=self.url1)
        time.sleep(3)
        self.verify_ip_masking_in_log(session=self.src_tg_sess,masked_ips=self.masked_ips,sp=self.sps[1],suricata=True)
        self.step.genInfo("Reboot the appliance and check for persistency")
        self.allspsessions[1].execute("reboot")
        time.sleep(120)
        self.allspsessions = []
        self.spsession = {}
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self.verify_logsettings(mask=self.mask, sp=self.sps[1])
        self.clearLogs()
        self.generate_ids_traffic(src_tgs_name=self.dst_tg_name, src_tg_ip=self.src_tg_eth1_ip, cmd=self.url1)
        time.sleep(3)
        self.verify_ip_masking_in_log(session=self.src_tg_sess, masked_ips=self.masked_ips, sp=self.sps[1],suricata=True)



    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        try:
            self.abortTraffic_and_clearlogs(only_source=True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            # self.removeSecpolrule(sp=self.sps[1])
            self.remove_logsettings_and_remotereceivers(sp=self.sps[1])
            self.deleteSecurityPolicy_vrf()







