import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_flow_reset_temp import SystemVxoaFlowResetTemp
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_flow_reset,
    pytest.mark.test_12_flow_reset_with_zone_change_in_inter_vrf_after_flow_reclassification
]
class Test12FlowResetVRFZBFChange(SystemVxoaVRFTemp,SystemVxoaFlowResetTemp,TestCase):
    """
    Flow Reset of Outbound/Inbound Flow with zone change after flow reclassification in inter vrf config.
    Description:  Flow Reset of Outbound/Inbound Flow with zone change after flow reclassification in inter vrf config..
    Supported Version:  <redacted-ip>+ <redacted-ip>+
    author: Jkumar

    steps:
        1.Create Zone and Segments and config them on intf's.
        1.Create Bio and enable subnet share VRF allow inter vrf config.
        2.start traffic and verify the flow and fetch the flow id.
        3.Change the zone on ecvb.
        4.Verify that flow reset by fetching flow id.
        5.remove the config.
    """

    def setUp(self):
        self.init()
        self.flow_ips = [self.tb_params['tga-eth1'],self.tb_params['tgb-eth1']]
        self.tgs = self.drive_data['tgs']
        self.netpk1 = self.rest.getAppliancesNepk(self.sps[0]['name'])
        self.netpk2 = self.rest.getAppliancesNepk(self.sps[1]['name'])
        self.ports = self.drive_data["ports"]
        self.interfaces = ["lan0"]
        self.vrfs=["green","yellow"]
        self.zones = ["Default", "Default"]
        self.BIOdetail = {'name': "Catchall",
                          'wanPorts': {"primary": ["1"], "backup": []},
                          'boostTraffic': True,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                             "localBreakout": {"primary": [], "backup": []}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}


    def test_12_flow_reset_with_zone_change_in_inter_vrf_after_flow_reclassification(self):
        self.step.genInfo("Create zone red/blue")
        self.create_zones()
        self.add_segments(segments=self.vrfs)
        time.sleep(60)
        self.enableSubnetSharing_vrf(self.sps)
        dest_ip = ".".join(self.flow_ips[1].split(".")[:-1]) + str(".0/24")
        self.addIntersegment_DNAT(self.vrfs[0], self.vrfs[1], dest_ip, priority="2000")
        self.update_deployment_profile_vrf(self.sps[0], interfaces=self.interfaces, vrfs=self.vrfs[:1],
                                           only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sps[1], interfaces=self.interfaces, vrfs=self.vrfs[1:],
                                           only_vrf_update=True)
        self.step.genInfo("Crete BIO")
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(30)
        self.addSecurityPolicy_vrf(src_segment=self.vrfs[0], dst_segment=self.vrfs[1],src_zone = "red", dst_zone = "red")
        self.addSecurityPolicy_vrf(src_segment=self.vrfs[1], dst_segment=self.vrfs[0],src_zone = "red", dst_zone = "red")
        time.sleep(60)
        self.sendallTraffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1],ping=True,src_ip=self.flow_ips[0],
                            udp_ports=self.ports[-1:],dst_ip=self.flow_ips[1])
        time.sleep(30)
        self.step.genInfo("Outbound flows")
        self.id1, self.seq1 = self.get_flow(netpk=self.netpk1, src=self.flow_ips[0], dst=self.flow_ips[1],
                                           protocol="tcp")
        self.step.genInfo("id %s " % self.id1)
        self.step.genInfo("seq %s " % self.seq1)
        self.id1_udp, self.seq1_udp = self.get_flow(netpk=self.netpk1, src=self.flow_ips[0], dst=self.flow_ips[1],
                                            protocol="udp")
        self.step.genInfo("id %s " % self.id1_udp)
        self.step.genInfo("seq %s " % self.seq1_udp)
        self.id1_icmp, self.seq1_icmp = self.get_flow(netpk=self.netpk1, src=self.flow_ips[0], dst=self.flow_ips[1],
                                                    protocol="icmp")
        self.step.genInfo("id %s " % self.id1_icmp)
        self.step.genInfo("seq %s " % self.seq1_icmp)
        expected_flow_details = [
                                {'section' : 'General',
                                 'sub_section' : 'Route',
                                 'flow_field' : 'Overlay',
                                 'value' : 'Catchall'
                                },
                                {'section': 'General',
                                 'sub_section': 'Route',
                                 'flow_field': 'Protocol',
                                 'value': 'tcp'
                                 },
                                    {'section': 'General',
                                     'sub_section': 'Security',
                                     'flow_field': 'Action',
                                     'value': 'Allow'
                                     }
                                ]


        #verfiy flow details
        self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1],port=self.ports[:1], sp=self.sps[0], multiple_details=True,
                         expected_flow_details=expected_flow_details)
        self.step.genInfo("Inbound Flows")
        self.id1_udp_vb, self.seq1_udp_vb = self.get_flow(netpk=self.netpk2, src=self.flow_ips[0], dst=self.flow_ips[1],
                                                    protocol="udp")
        self.step.genInfo("id_vb %s " % self.id1_udp_vb)
        self.step.genInfo("seq_vb %s " % self.seq1_udp_vb)
        self.id1_icmp_vb, self.seq1_icmp_vb = self.get_flow(netpk=self.netpk2, src=self.flow_ips[0], dst=self.flow_ips[1],
                                                      protocol="icmp")
        self.step.genInfo("id_vb %s " % self.id1_icmp_vb)
        self.step.genInfo("seq_vb %s " % self.seq1_icmp_vb)

        # self.abortTraffic(only_source=True)
        self.update_deployment_profile(
            sp=self.sps[1], all_update=False, zone_update=True, zones=[self.all_zones[0]], interfaces=["lan0"])
        time.sleep(120)
        self.step.genInfo("Outbound Flows Reset")
        self.id2, self.seq2 = self.get_flow(netpk=self.netpk1, src=self.flow_ips[0], dst=self.flow_ips[1],
                                            protocol="udp")
        self.step.genInfo("id1 %s id2 %s" % (self.id1_udp, self.id2))
        assert_true(self.id1_udp < self.id2, "flow has not been reset")
        self.id2, self.seq2 = self.get_flow(netpk=self.netpk1, src=self.flow_ips[0], dst=self.flow_ips[1],
                                            protocol="icmp")
        self.step.genInfo("id1 %s id2 %s" % (self.id1_icmp, self.id2))
        assert_true(self.id1_icmp < self.id2, "flow has not been reset")
        self.step.genInfo("Inbound Flows Reset")
        self.id2_vb, self.seq2_vb = self.get_flow(netpk=self.netpk2, src=self.flow_ips[0], dst=self.flow_ips[1],
                                            protocol="udp")
        self.step.genInfo("id1_vb %s id2_vb %s" % (self.id1_udp_vb, self.id2_vb))
        assert_true(self.id1_udp_vb < self.id2_vb, "flow has not been reset")
        self.id2_vb, self.seq2_vb = self.get_flow(netpk=self.netpk2, src=self.flow_ips[0], dst=self.flow_ips[1],
                                            protocol="icmp")
        self.step.genInfo("id1_vb %s id2_vb %s" % (self.id1_icmp_vb, self.id2_vb))
        assert_true(self.id1_icmp_vb < self.id2_vb, "flow has not been reset")

    def tearDown(self):
        try:
            self.removeBIO()
            self.delete_segments()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.disable_vrf()
            self.remove_zones()
            self.abortTraffic()




