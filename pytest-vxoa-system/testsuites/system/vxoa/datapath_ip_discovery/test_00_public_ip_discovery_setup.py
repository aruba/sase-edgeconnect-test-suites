import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vxoa_ip_discovery,
    pytest.mark.test_00_public_ip_discovery_setup
]
class TestPublicIpDiscoverySetup(SystemVxoaIpDiscoveryTemp, TestCase):
    """
    Setup for public ip discovery
    1. Need default BIO to be present in BIO page, if not present then setup testcase will create them.
    author: mchavda
    """

    def test_00_public_ip_discovery_setup(self):
        self.addLabel(wan_label={"9": {"name": "INET3", "active": True, "topology": 0}})
        time.sleep(60)
        self.tunnel_setting_ipsec_udp()
        self.update_deployment_profile_vrf(self.sp1)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        existingBIOs = [i['name'] for i in self.gmsrest.getOverlays()]
        if self.BIO2 not in existingBIOs:
            BIOdetail2 = {'name': self.BIO2,
                         'wanPorts': {"primary": [self.MPLS1, self.MPLS2, self.INET2, self.INET1], "backup": [self.LTE],
                                      "multiCrossConnect": {"Group1": [self.INET2, self.INET1, self.LTE]}},
                         'boostTraffic': False,
                         'bondingPolicy': 1,
                         'zoneId': 0,
                         'overlayFallbackOption': '1',
                         'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                            "localBreakout": {"primary": [self.INET2, self.INET1], "backup": [self.LTE]}},
                         'match': {"overlayAcl": "{\"data\":{\"Overlay_"+self.BIO2+"\":{\"entry\":{\"1010\":{\"dscp\":\"ef\",\"permit\":true,\"comment\":\"\"},\"1020\":{\"application\":\"RingCentral\",\"permit\":true,\"comment\":\"\"},\"1030\":{\"application\":\"8X8\",\"permit\":true,\"comment\":\"\"},\"1040\":{\"application\":\"SkypeForBusiness\",\"permit\":true,\"comment\":\"\"},\"1050\":{\"application\":\"BlueJeans\",\"permit\":true,\"comment\":\"\"},\"1060\":{\"application\":\"Zoom\",\"permit\":true,\"comment\":\"\"},\"1070\":{\"application\":\"Rtp\",\"permit\":true,\"comment\":\"\"},\"1080\":{\"application\":\"Rtp_mux\",\"permit\":true,\"comment\":\"\"},\"1090\":{\"application\":\"Rtp_video\",\"permit\":true,\"comment\":\"\"},\"1100\":{\"application\":\"Rtp_voice\",\"permit\":true,\"comment\":\"\"},\"1110\":{\"application\":\"Sip\",\"permit\":true,\"comment\":\"\"},\"1120\":{\"application\":\"Sip_tls\",\"permit\":true,\"comment\":\"\"},\"1130\":{\"application\":\"H_323\",\"permit\":true,\"comment\":\"\"},\"1140\":{\"application\":\"Rtcp\",\"permit\":true,\"comment\":\"\"},\"1150\":{\"app_group\":\"Voice\",\"permit\":true,\"comment\":\"\"},\"1160\":{\"app_group\":\"Real-Time\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
            self.createBIO(BIOdetail=BIOdetail2)
        time.sleep(10)
        if self.BIO3 not in existingBIOs:
            BIOdetail3 = {'name': self.BIO3,
                          'wanPorts': {"primary": [self.MPLS1, self.MPLS2, self.INET2, self.INET1], "backup": [self.LTE],
                                       "multiCrossConnect": {"Group1": [self.INET2, self.INET1, self.LTE]}},
                          'boostTraffic': False,
                          'bondingPolicy': 2,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                             "localBreakout": {"primary": [self.INET2, self.INET1], "backup": [self.LTE]}},
                          'match': {"overlayAcl": "{\"data\":{\"Overlay_"+self.BIO3+"\":{\"entry\":{\"1000\":{\"application\":\"Webex\",\"permit\":true,\"comment\":\"\"},\"1010\":{\"application\":\"Salesforce\",\"permit\":true,\"comment\":\"\"},\"1020\":{\"application\":\"SharePointOnline\",\"permit\":true,\"comment\":\"\"},\"1030\":{\"application\":\"Office365Exchange\",\"permit\":true,\"comment\":\"\"},\"1040\":{\"application\":\"Slack\",\"permit\":true,\"comment\":\"\"},\"1050\":{\"application\":\"Workday\",\"permit\":true,\"comment\":\"\"},\"1060\":{\"application\":\"Adp\",\"permit\":true,\"comment\":\"\"},\"1070\":{\"application\":\"ServiceNow\",\"permit\":true,\"comment\":\"\"},\"1080\":{\"application\":\"GoToMeeting\",\"permit\":true,\"comment\":\"\"},\"1090\":{\"application\":\"Atlassian\",\"permit\":true,\"comment\":\"\"},\"1100\":{\"application\":\"Marketo\",\"permit\":true,\"comment\":\"\"},\"1110\":{\"application\":\"Tableau\",\"permit\":true,\"comment\":\"\"},\"1120\":{\"application\":\"Citrix\",\"permit\":true,\"comment\":\"\"},\"1130\":{\"application\":\"SAP\",\"permit\":true,\"comment\":\"\"},\"1140\":{\"application\":\"Ms_terminal_services\",\"permit\":true,\"comment\":\"\"},\"1150\":{\"application\":\"Pcoip\",\"permit\":true,\"comment\":\"\"},\"1160\":{\"app_group\":\"Ecorg\",\"permit\":true,\"comment\":\"\"},\"1170\":{\"application\":\"Dns\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
            self.createBIO(BIOdetail=BIOdetail3)
        time.sleep(10)
        if self.BIO4 not in existingBIOs:
            BIOdetail4 = {'name': self.BIO4,
                          'wanPorts': {"primary": [self.MPLS1, self.MPLS2, self.INET2, self.INET1], "backup": [self.LTE],
                                       "multiCrossConnect": {"Group1": [self.INET2, self.INET1, self.LTE]}},
                          'boostTraffic': False,
                          'bondingPolicy': 2,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                             "localBreakout": {"primary": [self.INET2, self.INET1], "backup": [self.LTE]}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_"+self.BIO4+"\":{\"entry\":{\"1000\":{\"application\":\"Box\",\"permit\":true,\"comment\":\"\"},\"1010\":{\"application\":\"Dropbox\",\"permit\":true,\"comment\":\"\"},\"1020\":{\"application\":\"Github\",\"permit\":true,\"comment\":\"\"},\"1030\":{\"app_group\":\"Replication\",\"permit\":true,\"comment\":\"\"},\"1040\":{\"application\":\"Ftp\",\"permit\":true,\"comment\":\"\"},\"1050\":{\"application\":\"Sftp\",\"permit\":true,\"comment\":\"\"},\"1060\":{\"application\":\"Rsync-file-synchronization\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
            self.createBIO(BIOdetail=BIOdetail4)
        time.sleep(10)
        if self.BIO5 not in existingBIOs:
            BIOdetail5 = {'name': self.BIO5,
                          'wanPorts': {"primary": [self.MPLS1, self.MPLS2, self.INET2, self.INET1], "backup": [self.LTE],
                                       "multiCrossConnect": {"Group1": [self.INET2, self.INET1, self.LTE]}},
                          'boostTraffic': False,
                          'bondingPolicy': 2,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                             "localBreakout": {"primary": [self.INET2, self.INET1], "backup": [self.LTE]}},
                          'match': {"overlayAcl": "{\"data\":{\"Overlay_"+self.BIO5+"\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"Default overlay for all other traffic.\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
            self.createBIO(BIOdetail=BIOdetail5)

    def tearDown(self):
        self.step.genStep("Restore settings as part of Tear down process.")
        self.gmsrest.removeApplyOverlay()
        self.enableNATFlagUnderDeployment(self.sps[0], nat1='auto', nat2='auto', nat3='auto')
