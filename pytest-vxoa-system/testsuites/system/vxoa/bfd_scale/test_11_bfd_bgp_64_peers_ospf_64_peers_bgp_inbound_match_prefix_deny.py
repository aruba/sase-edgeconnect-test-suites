import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bfd_bgp_ospf_neighbor_scale,
    pytest.mark.test_11_bfd_bgp_64_peers_ospf_64_peers_bgp_inbound_match_prefix_deny
]
class Test11BfdBgp64PeersOspf64PeersBgpInboundMatchPrefixDeny(SystemVxoaBfdBgpOspfNeighborScaleTemp, TestCase):
    """
    Total of 128 Peers with BFD; 64 BGP & 64 OSPF peers on Default segment; 10 routes per peer;
    use default INBOUND & OUTBOUND route-map per peer for BGP.
    use default OUTBOUND route-map for OSPF.
    Config Default BGP Inbound map rule 100 to deny the routes <redacted-ip>, <redacted-ip> and <redacted-ip>

    Test steps:
        1. Initialize Spirent and reserve the ports.
        2. Change Default BGP Inbound map rule 100 to deny the below routes.
            <redacted-ip>, <redacted-ip> and <redacted-ip>
        3. Configure BGP with BFD on Spirent - Configure 64 devices with BGP, 10 routes per device.
        4. Configure BGP with BFD on ECVB on below sub-interfaces and segments.
           lan0.70 - Default segment - 64 peers
        5. Configure OSPF with BFD on Spirent - Configure 64 devices with OSPF, 10 routes per device.
        6. Configure OSPF with BFD on ECVB on below sub-interfaces and segments.
           lan0.10 - Default segment - 64 neighbors
        7. Verify BGP peers state on ECVB on default segments.
        8. Verify total 637 the BGP routes are installed on ECVB default segments excluding "<redacted-ip>, <redacted-ip> and <redacted-ip>".
        9. Verify BGP routes re-distribution from ECVB to ECVA1 via SD-WAN fabric on default segment.
       10. Verify OSPF neighbors state on ECVB on default segments.
       11. Verify OSPF routes on ECVB on default segments.
       12. Verify OSPF routes re-distribution from ECVB to ECVA1 via SD-WAN fabric on default segment.
       13. Verify 128 bfd sessions are up on ECVB.

    author: lab_user
    Category/group: Routing
    Feature: BGP, OSPF neighbor scale with BFD
    Supported version: <redacted-ip> and above
    """

    def init(self):
        self.org_bgp_inbound_map = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.sp_b)
        self.spirent_ospf_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[0], 'no_of_ospf_devices': 64, 'no_of_routes_per_device': self.rts_per_device}]
        self.spirent_bgp_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[6], 'no_of_bgp_devices': 64, 'no_of_routes_per_device': self.rts_per_device}]

        self.sp_ospf_conf_data = [{'segment': self.default_segment,
                                   'sp': self.sp_b,
                                   'rtr_id': self.default_segment_rtr_id,
                                   'area': self.ospf_area,
                                   'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[0]),
                                   'neighbors_cnt': 64,
                                   'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[0]: 64}}
                                  ]

        self.sp_bgp_conf_data = [{'segment': self.default_segment,
                                  'sp': self.sp_b,
                                  'rtr_id': self.default_segment_rtr_id,
                                  'peers_cnt': 64,
                                  'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[6]: 64},
                                  'sp_asn': self.sp_bgp_asn,
                                  'peer_asn': self.spirent_bgp_asn}
                                 ]

    def before(self):
        bgp_inbound_map = copy.deepcopy(self.org_bgp_inbound_map)
        all_rts = self.prepareExpBgpRoutesOnSp()
        deny_rts = all_rts[:3]
        self.exp_bgp_rts_on_sp = [x for x in all_rts if x not in deny_rts]
        bgp_inbound_map[self.default_bgp_inbound_rtmap]['prio'][self.bgp_inbound_prio[0]]['match']['prefix'] = ''
        bgp_inbound_map[self.default_bgp_inbound_rtmap]['prio'][self.bgp_inbound_prio[0]]['set']['action'] = 'permit'
        bgp_inbound_map[self.default_bgp_inbound_rtmap]['prio']['100'] = {
                                                                            "comment": "",
                                                                            "enabled": True,
                                                                            "gms_marked": False,
                                                                            "match": {
                                                                              "prefix": ' | '.join(deny_rts),
                                                                              "src_proto": "bgp"
                                                                            },
                                                                            "set": {
                                                                              "action": "deny"
                                                                            }
                                                                         }
        self.step.genStep('Adding the routes "%s" for match criteria and set action deny' % deny_rts)
        appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, bgp_inbound_map, self.sp_b)

    def after(self):
        self.verify_bfd_session_count(self.sp_b, 128)

    def test_11_bfd_bgp_64_peers_ospf_64_peers_bgp_inbound_match_prefix_deny(self):
        self.systemVxoaBfdBgpOspfNeighborScaleTemp()

    def tearDown(self):
        try:
            self.step.genStep("Restore BGP inbound route maps on the appliance %s." % self.sp_b['name'])
            appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.org_bgp_inbound_map, self.sp_b)
            self.spirentCleanup()
            self.removeOspfOnSp(self.sp_ospf_conf_data)
            self.removeBgpOnSp(self.sp_bgp_conf_data)
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

