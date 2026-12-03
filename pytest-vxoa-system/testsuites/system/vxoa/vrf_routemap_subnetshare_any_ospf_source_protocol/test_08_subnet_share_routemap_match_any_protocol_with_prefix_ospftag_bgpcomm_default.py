import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_any_ospf,
    pytest.mark.test_08_subnet_share_routemap_match_any_protocol_with_prefix_ospftag_bgpcomm_default
]
class TestSubnetShareRouteMapMatchAnyPorotcolWithPrefixOspftagBgpCommDefault(VxoaSubnetShareRouteMapAnyOspfVrfTemp, TestCase):
    """
    VXOA-58559: Testcase to Verify that prefix, ospftag, bgp communities with source protocol ANY in route map match criteria works with default vrf.
    author: gboga
    """

    def init(self):
        self.vr1_static_rts = self.drive_data['vr1_static_routes']
        self.expected_prefix_ip1 = self.vr1_static_rts[0]
        self.vr5_static_rts = self.drive_data['vr5_static_routes']
        self.expected_prefix_ip2 = self.vr5_static_rts[0]
        self.ospf_default_route_tag = '1420'
        #self.ospf_default_route_tag_second = '1420'
        self.appliance_a = 'a'
        self.appliance_b = 'b'
        self.routemap_name = 'routemap_default_segment'
        self.bgp_communities = '300:400'
        self.vr_subnet_mask = self.drive_data['subnetmasks']
        self.vr1_nexthop = self.drive_data['nexthops'][1]
        self.vr5_nexthop = self.drive_data['nexthops'][3]
        self.vrs_name = [self.drive_data['vrnames'][0], self.drive_data['vrnames'][4]]
        self.vrs = createSpecificVRInfo(self.vrs_name)
        self.org_maps = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.appliance_a)
        self.bgp_in_maps_orig = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.appliance_a)

    def test_08_subnet_share_routemap_match_any_protocol_with_prefix_ospftag_bgpcomm_default(self):

        self.init()

        routemap_default_segment_prefix_ospftag_bgp_comm = {self.routemap_name: {
            "self": self.routemap_name,
            "map_type": "subshare-out",
            "prio": {
                "10": {
                    "self": 10,
                    "comment": "",
                    "enabled": True,
                    "gms_marked": False,
                    "match": {
                        'src_proto': 'proto_any',
                        'comm_flt': self.bgp_communities,
                        'ospf_tag': self.ospf_default_route_tag,
                        'prefix': self.expected_prefix_ip1
                    },
                    "set": {
                        'action': 'permit'
                    }
                }
            }
        }
        }

        routemap_default_segment_any = {self.routemap_name: {
            "self": self.routemap_name,
            "map_type": "subshare-out",
            "prio": {
                "10": {
                    "self": 10,
                    "comment": "",
                    "enabled": True,
                    "gms_marked": False,
                    "match": {
                        'src_proto': 'proto_any'
                    },
                    "set": {
                        'action': 'permit'
                    }
                }
            }
        }
        }

        bgp_in_maps = copy.deepcopy(self.bgp_in_maps_orig)
        bgp_in_maps['default_rtmap_bgp_inbound_br']['prio']['65535']['set']['bgp_community'] = self.bgp_communities
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, bgp_in_maps, self.appliance_a)
        time.sleep(30)

        self.step.genStep('Add static routes on the vr 1')
        self.addStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr1_static_rts[0].split('/')[0], self.vr_subnet_mask[0], self.vr1_nexthop, self.ospf_default_route_tag)

        self.step.genStep('Add static routes on the vr 5')
        self.addStaticRouteOnVR(self.vrs[1]['vr_sess'], self.vr5_static_rts[0].split('/')[0], self.vr_subnet_mask[0], self.vr5_nexthop)

        self.step.genStep('Add a new route map "routemap_default_segment" prefix, ospftag, bgp communities in match criteria with source protocol any and assign it to the red segment on Appliance A')
        self.addRouteMap(routemap_default_segment_prefix_ospftag_bgp_comm, self.appliance_a, str(self.default_segment_id))
        self.step.genStep('Verify routes with prefix, ospftag, bgp communities match criteria %s %s %s on SDWAN fabric on default VRF.' % (self.expected_prefix_ip1, self.ospf_default_route_tag, self.bgp_communities))
        expected_data = []
        result = self.verifyRoutes(self.appliance_b, str(self.default_segment_id), expected_data, learned_ospf=True, learned_bgp=True, nEntries=0)
        assert_true(result, "Validation of prefix, ospftag, bgp communities in match criteria with source protocol any in routemap is failed")

        self.step.genStep('Add a new route map "routemap_default_segment" source protocol any and assign it to the default segment on Appliance A')
        self.addRouteMap(routemap_default_segment_any, self.appliance_a, str(self.default_segment_id))
        self.step.genStep('Verify routes with any source protocol match criteria on SDWAN fabric on default VRF.')
        expected_data = [{'prefix': self.expected_prefix_ip1, 'community': self.bgp_communities}, {'prefix': self.expected_prefix_ip2, 'routeTag': self.ospf_default_route_tag}]
        result = self.verifyRoutes(self.appliance_b, str(self.default_segment_id), expected_data, learned_ospf=True, learned_bgp=True)
        assert_true(result, "Validation of prefix, ospftag, bgp communities in match criteria with source protocol any in routemap is failed")

    def tearDown(self):

        try:
            self.step.genStep('Delete the added maps.')
            self.step.genStep('Unassign the route map "routemap_default_segment" from the default segment and remove the route map on Appliance A')
            system = applianceGetByIndex(RestURL.SYSTEM, self.appliance_a)
            system['auto_subnet']['vrf'][str(self.default_segment_id)]['rtmap_to_subshare'] = str(list(self.org_maps.keys())[0])
            appliancePostByIndex(RestURL.SYSTEM, system, self.appliance_a)
            appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.org_maps, self.appliance_a)
            self.step.genStep('Remove static routes on the vr 1')
            self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr1_static_rts[0].split('/')[0], self.vr_subnet_mask[0], self.vr1_nexthop)
            self.step.genStep('Remove static routes on the vr 5')
            self.restoreStaticRouteOnVR(self.vrs[1]['vr_sess'], self.vr5_static_rts[0].split('/')[0], self.vr_subnet_mask[0], self.vr5_nexthop)
            self.step.genStep('updating bgp route map with default data')
            appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.bgp_in_maps_orig, self.appliance_a)

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
