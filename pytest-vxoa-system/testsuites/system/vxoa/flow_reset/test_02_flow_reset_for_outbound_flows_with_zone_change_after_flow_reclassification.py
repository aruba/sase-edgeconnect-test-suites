import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_flow_reset_temp import SystemVxoaFlowResetTemp



pytestmark = [
    pytest.mark.systemtest_vxoa_flow_reset,
    pytest.mark.test_02_flow_reset_for_outbound_flows_with_zone_change_after_flow_reclassification
]
class Test02FlowResetWithOutboundFlowsZBFChangeOnLan0(SystemVxoaFlowResetTemp,TestCase):
    """
    Flow Reset of Outbound Flow with zone change after flow reclassification.
    Description: Outbound Flow should get reset after zone change.
    Supported Version:  <redacted-ip>+ <redacted-ip>+
    author: Jkumar

    steps:
        1.start traffic and verify flow accepted.
        2.start and verify the flow and fetch the flow id.
        3.Create Zone red.
        4.Apply zone to wna0 intf.
        5.Verify that flow reset by fetching flow id.
        6.remove the config.
    """

    def setUp(self):
        self.init()

        self.flow_ips = [self.tb_params['tga-eth1'], self.tb_params['tgb-eth1']]
        self.tgs = self.drive_data['tgs']
        self.netpk1 = self.rest.getAppliancesNepk(self.sps[0]['name'])
        self.ports = self.drive_data["ports"]
        self.step.genInfo("Create zone red/blue")
        self.create_zones()


    def test_02_flow_reset_for_outbound_flows_with_zone_change_after_flow_reclassification(self):
        self.sendallTraffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1], ping=True,
                            src_ip=self.flow_ips[0],
                            udp_ports=self.ports[-1:], dst_ip=self.flow_ips[1])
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

        # verfiy flow details
        self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], port=self.ports[:1], sp=self.sps[0],
                              multiple_details=True,
                              expected_flow_details=expected_flow_details)
        self.step.genInfo("apply red zone to wan0 interfaces")
        self.update_deployment_profile(
            sp=self.sps[0], all_update=False, zone_update=True, zones=[self.all_zones[0]], interfaces=["wan0"])
        time.sleep(90)
        self.id2, self.seq2 = self.get_flow(netpk=self.netpk1, src=self.flow_ips[0], dst=self.flow_ips[1],
                                            protocol="tcp")
        self.step.genInfo("id1 %s id2 %s" % (self.id1, self.id2))
        assert_true(self.id1 < self.id2, "flow has not been reset")
        self.id2, self.seq2 = self.get_flow(netpk=self.netpk1, src=self.flow_ips[0], dst=self.flow_ips[1],
                                            protocol="udp")
        self.step.genInfo("id1 %s id2 %s" % (self.id1_udp, self.id2))
        assert_true(self.id1_udp < self.id2, "flow has not been reset")
        self.id2, self.seq2 = self.get_flow(netpk=self.netpk1, src=self.flow_ips[0], dst=self.flow_ips[1],
                                            protocol="icmp")
        self.step.genInfo("id1 %s id2 %s" % (self.id1_icmp, self.id2))
        assert_true(self.id1_icmp < self.id2, "flow has not been reset")

    def tearDown(self):
        try:
            self.update_deployment_profile(
                sp=self.sps[0], all_update=False, zone_update=True, zones=[self.all_zones[2]], interfaces=["wan0"])
            time.sleep(90)
            self.abortTraffic()
            self.resetFlows(spsessions=self.spsessions)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.zones_eeenable()
            self.remove_zones()
            self.removeBIO()



