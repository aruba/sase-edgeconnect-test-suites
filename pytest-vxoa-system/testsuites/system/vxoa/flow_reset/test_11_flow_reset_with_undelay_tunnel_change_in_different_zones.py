import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_flow_reset_temp import SystemVxoaFlowResetTemp



pytestmark = [
    pytest.mark.systemtest_vxoa_flow_reset,
    pytest.mark.test_11_flow_reset_with_undelay_tunnel_change_in_different_zones
]
class Test11FlowresetWithUndelayTunnelChangeInDifferentZones(SystemVxoaFlowResetTemp,TestCase):
    """
    Flow Reset of Flow with underlay tunnel change in different_zones from overlay tunnel.
    Description: Flow Not Reset of Flow with zbf inbound policy drop after flow reclassification
    Supported Version:  <redacted-ip>+ <redacted-ip>+
    author: Jkumar

    steps:
        1.Create BIO and start tcp/udp/icmp traffic and verify flow accepted.
        2.create/configure zone on intf and allow inter zone.
        3.configure route policy to route traffic vis underlay tunnel in differnet zone.
        3.Verify that no new flows are created with same end ips and new flow id.
        4.Verify that flow not reset by fetching flow id ans seq id.
        5.remove the config.by fetching flow id ans seq id.
        6.remove the config.
    """

    def setUp(self):
        self.init()
        self.flow_ips = [self.tb_params['tga-eth1'],self.tb_params['tgb-eth1']]
        self.tgs = self.drive_data['tgs']
        self.netpk1 = self.rest.getAppliancesNepk(self.sps[0]['name'])
        self.ports = self.drive_data["ports"]
        self.zones_eedisable()
        self.tunnel_internet = "to_%s_INET1-INET1" % self.sps[1]['name']

    def test_11_flow_reset_with_undelay_tunnel_change_in_different_zones(self):
        self.step.genInfo("Create zone red/blue")
        self.create_zones()
        self.update_deployment_profile(
            sp=self.sps[0], all_update=False, zone_update=True, zones=[self.all_zones[1]], interfaces=["wan1"])
        self.update_deployment_profile(
            sp=self.sps[1], all_update=False, zone_update=True, zones=[self.all_zones[1]], interfaces=["wan1"])
        self.config_to_allow_inter_zone_traffic()
        self.config_to_allow_inter_zone_traffic(sp=self.sps[1])
        self.step.genInfo("Crete BIO-1")
        self.BIOdetail = {'name': "Catchall",
                          'wanPorts': {"primary": ["1"], "backup": ["2"]},
                          'boostTraffic': True,
                          'zoneId': 1,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                             "localBreakout": {"primary": [], "backup": []}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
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
        self.step.genInfo("create route policy to route traffic to INET1 underlay tunnel")
        self.__create_route_policies()
        time.sleep(160)
        self.id2, self.seq2 = self.get_flow(netpk=self.netpk1,src=self.flow_ips[0], dst=self.flow_ips[1], protocol="tcp")
        self.step.genInfo("id1 %s id2 %s" % (self.id1,self.id2))
        assert_true(self.id1 <  self.id2,"TCP flow has not been reset")
        self.id2, self.seq2 = self.get_flow(netpk=self.netpk1, src=self.flow_ips[0], dst=self.flow_ips[1],
                                            protocol="udp")
        self.step.genInfo("id1 %s id2 %s" % (self.id1_udp, self.id2))
        assert_true(self.id1_udp < self.id2, "UDP flow has not been reset")
        self.id2, self.seq2 = self.get_flow(netpk=self.netpk1, src=self.flow_ips[0], dst=self.flow_ips[1],
                                            protocol="icmp")
        self.step.genInfo("id1 %s id2 %s" % (self.id1_icmp, self.id2))
        assert_true(self.id1_icmp < self.id2, "ICMP flow has not been reset")


    def tearDown(self):
        try:
            self.abortTraffic()
            self.remove_zones()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.zones_eeenable()
            self.removeBIO()


    def __create_route_policies(self, sps=None, priority=10, overlay_id=0, auto_ena=False, auto_mod='default',
                              drop_ena=False,intf_label='INET1'):
        '''
        Adds a rule to map1,
        :return:
        '''
        if sps is None:
            sps = self.sps[0]

        underlay_tunnels = applianceGetBySp(RestURL.TUNNELS, sps)
        for tunnel_id, tunnel in list(underlay_tunnels.items()):
            if tunnel['gms_marked'] and tunnel['admin'] == 'up' and intf_label in tunnel["alias"]:
                underlay_tunnel, underlay_tunnel_name = tunnel_id, tunnel["alias"]
                break
        self.step.genStep("post data to add new map1 to routepolicy")
        json_data = applianceGetBySp(RestURL.ROUTE_MAPS, sps)

        json_data['data']['map1']['prio'][priority] = {
            "self": priority,
            "comment": "",
            "gms_marked": False,
            "match": {
                "0": {
                    "self": 0,
                    "acl": ""
                }
            },
            "set": {
                "0": {
                    "self": 0,
                    "auto_ena": auto_ena,
                    "auto_mod": auto_mod,
                    "auto_overlay": overlay_id,
                    "auto_prefif": "none",
                    "down_action": "pass-through",
                    "drop_ena": drop_ena,
                    "passthru_ena": False,
                    "passthru_shape_ena": True,
                    "peer": "",
                    "tun_pri": underlay_tunnel
                }
            }
        }


        self.step.genStep("Add/update route policy: %s" % json_data)
        appliancePostBySp(RestURL.ROUTE_MAPS, json_data, sps)



