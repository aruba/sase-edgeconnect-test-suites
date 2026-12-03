import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_flow_reset_temp import SystemVxoaFlowResetTemp



pytestmark = [
    pytest.mark.systemtest_vxoa_flow_reset,
    pytest.mark.test_05_flow_not_reset_with_no_zone_andpolicy_change
]
class Test05FlowNotRestWithNoZoneChange(SystemVxoaFlowResetTemp,TestCase):
    """
    Flow Not Reset of Flow with no zone change and no Policy Change after flow reclassification.
    Description: Flow Not Reset of Flow with no zone change and no Policy Change after flow reclassification
    Supported Version:  <redacted-ip>+ <redacted-ip>+
    author: Jkumar

    steps:
        1.Create BIO and start tcp/udp/icmp traffic and verify flow accepted.
        2.fetch the flow id and seq id wait for 3 min.
        3.Verify that no new flows are created with same end ips and new flow id.
        4.Verify that flow not reset by fetching flow id ans seq id.
        5.remove the config.
    """

    def setUp(self):
        self.init()
        self.flow_ips = [self.tb_params['tga-eth1'],self.tb_params['tgb-eth1']]
        self.tgs = self.drive_data['tgs']
        self.netpk1 = self.rest.getAppliancesNepk(self.sps[0]['name'])
        self.ports = self.drive_data["ports"]

    def test_05_flow_not_reset_with_no_zone_andpolicy_change(self):
        self.step.genInfo("Crete BIO-1")
        self.BIOdetail = {'name': "Catchall",
                          'wanPorts': {"primary": ["1"], "backup": []},
                          'boostTraffic': True,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                             "localBreakout": {"primary": [], "backup": []}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        self.sendallTraffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1],ping=True,src_ip=self.flow_ips[0],
                            udp_ports=self.ports[-1:],dst_ip=self.flow_ips[1],tcp_traffic_duration=200,
                       udp_traffic_duration=200)
        time.sleep(30)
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
        time.sleep(90)
        # self.sendallTraffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1],ping=False,src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])
        self.id2, self.seq2 = self.get_flow(netpk=self.netpk1,src=self.flow_ips[0], dst=self.flow_ips[1], protocol="tcp")
        self.step.genInfo("id1 %s id2 %s" % (self.id1,self.id2))
        assert_true(self.id1==self.id2,"TCP flow has been reset")
        self.id2, self.seq2 = self.get_flow(netpk=self.netpk1, src=self.flow_ips[0], dst=self.flow_ips[1],
                                            protocol="udp")
        self.step.genInfo("id1 %s id2 %s" % (self.id1_udp, self.id2))
        assert_true(self.id1_udp == self.id2, "UDP flow has been reset")
        self.id2, self.seq2 = self.get_flow(netpk=self.netpk1, src=self.flow_ips[0], dst=self.flow_ips[1],
                                            protocol="icmp")
        self.step.genInfo("id1 %s id2 %s" % (self.id1_icmp, self.id2))
        assert_true(self.id1_icmp == self.id2, "ICMP flow has been reset")


    def tearDown(self):
        try:
            self.abortTraffic()
            self.remove_zones()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.removeBIO()
            # self.zones_eeenable()
            # self.resetFlows(spsessions=self.spsessions)


