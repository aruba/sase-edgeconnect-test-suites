import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_flow_reset_temp import SystemVxoaFlowResetTemp



pytestmark = [
    pytest.mark.systemtest_vxoa_flow_reset,
    pytest.mark.test_08_flow_not_reset_with_overlay_change_after_flow_reclassification
]
class Test08FlowNotresetWithOverlayChangeAfterFlowReclassification(SystemVxoaFlowResetTemp,TestCase):
    """
    Flow not Reset of Outbound Flow with Overlay zone change after flow reclassification.
    Description:  Flow not Reset of Outbound Flow with Overlay zone change after flow reclassification
    Supported Version: <redacted-ip>+ <redacted-ip>+
    author: Jkumar

    steps:
        1.Create 2 Bio and with zones.
        2.start traffic and verify the flow and fetch the flow id.
        3.Change the overlay order.
        4.Verify that flow not reset by fetching flow id.
        5.remove the config.
    """

    def setUp(self):
        self.init()
        self.flow_ips = [self.tb_params['tga-eth1'],self.tb_params['tgb-eth1']]
        self.tgs = self.drive_data['tgs']
        self.netpk1 = self.rest.getAppliancesNepk(self.sps[0]['name'])
        self.ports = self.drive_data["ports"]

    def test_08_flow_not_reset_with_overlay_change_after_flow_reclassification(self):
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
        time.sleep(30)
        self.step.genInfo("Crete BIO-2")
        self.BIOdetail = {'name': "Catchall_2",
                          'wanPorts': {"primary": ["1"], "backup": []},
                          'boostTraffic': True,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                             "localBreakout": {"primary": [], "backup": []}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall_2\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(BIO='Catchall_2',sps=self.sps)
        time.sleep(30)
        self.sendallTraffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1],ping=True,src_ip=self.flow_ips[0],
                            udp_ports=self.ports[-1:],dst_ip=self.flow_ips[1])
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
        self.change_overlay_order()
        time.sleep(120)
        self.id2, self.seq2 = self.get_flow(netpk=self.netpk1,src=self.flow_ips[0], dst=self.flow_ips[1], protocol="tcp")
        self.step.genInfo("id1 %s id2 %s" % (self.id1,self.id2))
        assert_true(self.id1 == self.id2,"TCP flow has been reset")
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
            # self.remove_zones()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.removeBIO()
            # self.zones_eeenable()
            # self.resetFlows(spsessions=self.spsessions)

    def createBIO(self, BIOdetail):
        self.step.genStep("Creating overlays")
        self.ol_id = self.gmsrest.addOverlay(BIOdetail)
        self.step.genInfo("Overlays created")


