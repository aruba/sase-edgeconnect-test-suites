import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_intra_segment_flow_redirection,
    pytest.mark.test_00_aa_intra_segment_flow_redirection_setup
]
class TestIntraSegmentFLowRedirectionSuiteSetup(VxoaIntraSegmentFlowRedirectionVrfTemp, TestCase):
    """
    VXOA-58540: Testcase to setup environment for intra segment flow redirection feature Test.
    author: gboga
    Feature: intra_segment_flow_redirection
    test steps:
                1. update deployment page for appliance A and B with LAN1 interface having <redacted-ip> and <redacted-ip> IPS
                2. creating red segment
                3. enabling subnet sharing for red segment
                4. enable vrrp between appliance A and B in default segment. Appliance B as master and A as backup
                5. enable flow redirection between appliance A and B
                6. configure peer priority in appliance D as A
                7. creating bio with boost enabled and apply
                8. add firewall zones
                9. add required routes in TGA and TGD
    supported version: 9.4.1
    """
    def init(self):

        self.flow_redirection_interface = self.drive_data["flow_redirection_interface"][0]
        # self.appa_lan1_sub_interface_ip = self.drive_data["flow_redirect_subnet"][0]
        # self.appb_lan1_sub_interface_ip = self.drive_data["flow_redirect_subnet"][1]
        self.flow_redirection_data = {
            # SP
            '0': {
                    "flow_redir": True,
                    "interface": self.flow_redirection_interface,
                    "peerIPStatusList": [
                        {
                            "peerIP": self.drive_data["flow_redirect_ips"][1]
                        }
                    ],
                    "wait_time": 50
            },
            '1': {
                  "flow_redir": True,
                  "interface": self.flow_redirection_interface,
                  "peerIPStatusList": [
                    {
                      "peerIP": self.drive_data["flow_redirect_ips"][0]
                    }
                  ],
                  "wait_time": 50
                }
        }

        self.peer_priority_data = {
                          self.sp1['name']: {
                            "metric": 0,
                            "priority": 1000
                          }
                        }

        self.license_data = {
                              "license": {
                                "boost": {
                                  "bandwidth": 100000,
                                  "enable": True
                                }
                              }
                            }

        self.bio_details = {'name': self.BIO,
                     'wanPorts': {"primary": ['1'], "backup": []},
                     'boostTraffic': True,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

    def test_00_aa_intra_segment_flow_redirection_setup(self):

        self.init()
        self.step.genInfo("add lan1 and vlan1 interface on appliance A and B")
        for index, spsession in enumerate(self.allspsessions[0:2]):
            spsession.execute("system router rtr5 create interface lan1 lan")
            spsession.execute(("system router rtr5 ip %s /24 nexthop 0.0.0.0 vlan 0") % self.drive_data["flow_redirect_ips"][index])
            spsession.execute("system router rtr5 ip %s inbound-max-bw 0" % self.drive_data["flow_redirect_ips"][index])
            spsession.execute("system router rtr5 ip %s outbound-max-bw 0" % self.drive_data["flow_redirect_ips"][index])
            spsession.execute("system router rtr5 ip %s security-mode 0" % self.drive_data["flow_redirect_ips"][index])
            spsession.execute("system router rtr5 ip %s segment 0" % self.drive_data["flow_redirect_ips"][index])
            spsession.execute("system router rtr5 ip %s target-in-thres 95.000000000" % self.drive_data["flow_redirect_ips"][index])
            spsession.execute("system router rtr5 ip %s target-out-thres 95.000000000" % self.drive_data["flow_redirect_ips"][index])
            spsession.execute("system router rtr5 ip %s zone 0" % self.drive_data["flow_redirect_ips"][index])
            spsession.execute(("system router rtr5 ip %s /24 nexthop 0.0.0.0 vlan 1") % self.drive_data["flow_redirect_vlan_ips"][index])
            spsession.execute("system router rtr5 ip %s inbound-max-bw 0" % self.drive_data["flow_redirect_vlan_ips"][index])
            spsession.execute("system router rtr5 ip %s outbound-max-bw 0" % self.drive_data["flow_redirect_vlan_ips"][index])
            spsession.execute("system router rtr5 ip %s security-mode 0" % self.drive_data["flow_redirect_vlan_ips"][index])
            spsession.execute("system router rtr5 ip %s segment 0" % self.drive_data["flow_redirect_vlan_ips"][index])
            spsession.execute("system router rtr5 ip %s target-in-thres 95.000000000" % self.drive_data["flow_redirect_vlan_ips"][index])
            spsession.execute("system router rtr5 ip %s target-out-thres 95.000000000" % self.drive_data["flow_redirect_vlan_ips"][index])
            spsession.execute("system router rtr5 ip %s zone 0" % self.drive_data["flow_redirect_vlan_ips"][index])

        self.step.genInfo("Configure labels")
        labels_data = {"wan": {"1": {"name": "MPLS1", "active": True, "topology": 0},
                               "2": {"name": "INET1", "active": True, "topology": 0},
                               "3": {"name": "LTE", "active": True, "topology": 2},
                               "6": {"name": "INET2", "active": True, "topology": 0},
                               "7": {"name": "MPLS2", "active": True, "topology": 0}},
                       "lan": {"4": {"name": "Voice", "active": True, "topology": 0},
                               "5": {"name": "Data", "active": True, "topology": 0}}}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, labels_data)
        time.sleep(60)
        self.step.genInfo("update the labels for all the appliance")
        self.allspsessions[0].execute("system router rtr3 ip %s label 1" % self.tb_params["ECVA-WAN0"])
        self.allspsessions[0].execute("system router rtr4 ip %s label 2" % self.tb_params["ECVA-WAN1"])
        self.allspsessions[1].execute("system router rtr3 ip %s label 1" % self.tb_params["ECVB-WAN0"])
        self.allspsessions[2].execute("system router rtr3 ip %s label 1" % self.tb_params["ECVC-WAN0"])
        self.allspsessions[2].execute("system router rtr4 ip %s label 2" % self.tb_params["ECVC-WAN1"])
        self.allspsessions[2].execute("system router rtr5 ip %s label 7" % self.tb_params["ECVC-WAN2"])
        self.allspsessions[3].execute("system router rtr2 ip %s label 1" % self.tb_params["ECVD-WAN0"])

        # self.step.genInfo("disable enforce overlay on all the appliances")
        # for session in self.allspsessions:
        #     session.execute("system enforce-overlay disable")
        self.step.genInfo("add segments")
        self.add_segments(self.all_segments[1:])
        segments = self.get_segments()
        self.step.genInfo("Available segments: %s" % segments)
        assert_true(all(seg in [seg_details['name'] for seg_details in segments] for seg in self.all_segments), "Unable to find added segment")
        self.step.genInfo("add firewall zones")
        self.add_zones(self.zones[1:])
        time.sleep(60)
        self.step.genInfo("Configure boost license on all the appliances")
        self.configLicense(self.license_data, self.sps)
        time.sleep(60)
        self.enableSubnetSharing_vrf(self.sps)
        self.createBIO_vrf(self.bio_details)
        time.sleep(30)
        self.applyBIO(BIO=self.BIO, sps=self.sps)
        time.sleep(60)
        self.step.genInfo("Configure peer priority on appliance D")
        self.configPeerPriority(self.peer_priority_data, self.sp4)
        self.step.genInfo("Configure flow redirection on appliance A and B")
        self.configFlowRedirection(self.flow_redirection_data)
        self.step.genInfo("Configure vrrp on appliance A and B. B is master and A is backup")
        self.configVRRPByRest(self.vrrp_cfg)
        self.step.genInfo("Configure routes on TGA")
        self.tgs[0].execute(("ip route add " + lab_credentials.get('ip_2168') + "/24 via %s dev eth0") % self.tb_params["MGMT0-GATEWAY"])
        self.tgs[0].execute(("ip route add " + lab_credentials.get('ip_2220') + "/24 via %s dev eth0") % self.tb_params["MGMT0-GATEWAY"])
        self.tgs[0].execute(("ip route add " + lab_credentials.get('ip_2221') + "/24 via %s dev eth0") % self.tb_params["MGMT0-GATEWAY"])
        self.tgs[0].execute("route del default gw %s dev eth0" % self.tb_params["MGMT0-GATEWAY"])
        self.tgs[0].execute(("route add default gw %s netmask 255.255.255.0 dev eth1") % self.tb_params["VRRP_AB-IP"])
        subnet_ip = self.tb_params["ECVD-LAN0"].rsplit('.', 1)[0] + '.0/24'
        self.tgs[0].execute("route add -net %s dev eth1 gw %s" % (subnet_ip, self.tb_params["VRRP_AB-IP"]))
        self.step.genInfo("Configure routes on TGD")
        self.tgs[1].execute(("ip route add " + lab_credentials.get('ip_2168') + "/24 via %s dev eth0") % self.tb_params["MGMT0-GATEWAY"])
        self.tgs[1].execute(("ip route add " + lab_credentials.get('ip_2220') + "/24 via %s dev eth0") % self.tb_params["MGMT0-GATEWAY"])
        self.tgs[1].execute(("ip route add " + lab_credentials.get('ip_2221') + "/24 via %s dev eth0") % self.tb_params["MGMT0-GATEWAY"])
        self.tgs[1].execute("route del default gw %s dev eth0" % self.tb_params["MGMT0-GATEWAY"])
        self.tgs[1].execute(("route add default gw %s netmask 255.255.255.0 dev eth1") % self.tb_params["ECVD-LAN0"])
        subnet_ip = self.tb_params["VRRP_AB-IP"].rsplit('.', 1)[0] + '.0/24'
        self.tgs[1].execute("route add -net %s dev eth1 gw %s" % (subnet_ip, self.tb_params["ECVD-LAN0"]))

        # self.update_deployment_profile_vrf(self.sps[0], interfaces=self.ecva_intfs, labels=self.ecva_labels, vrfs=self.ecva_vrfs)
        # self.update_deployment_profile_vrf(self.sps[1], interfaces=self.ecvb_intfs, labels=self.ecvb_labels, vrfs=self.ecvb_vrfs)

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




