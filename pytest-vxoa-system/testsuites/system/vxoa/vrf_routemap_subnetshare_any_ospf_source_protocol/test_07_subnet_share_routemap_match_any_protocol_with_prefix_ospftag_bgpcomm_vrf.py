import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_any_ospf,
    pytest.mark.test_07_subnet_share_routemap_match_any_protocol_with_prefix_ospftag_bgpcomm_vrf
]
class TestSubnetShareRouteMapMatchAnyPorotcolWithPrefixOspftagBgpCommVRF(VxoaSubnetShareRouteMapAnyOspfVrfTemp, TestCase):
    """
    VXOA-58547: Testcase to Verify that prefix, ospftag, bgp communities with source protocol ANY in route map match criteria works with vrf.
    author: gboga
    """

    def init(self):
        self.vr3_static_rts = self.drive_data['vr3_static_routes']
        self.vr6_static_rts = self.drive_data['vr6_static_routes']
        self.expected_prefix_ip1 =  self.vr3_static_rts[0]
        self.expected_prefix_ip2 = self.vr6_static_rts[0]
        self.ospf_default_route_tag = '1410'
        #self.ospf_default_route_tag_second = '1410'
        self.appliance_a = 'a'
        self.appliance_b = 'b'
        self.routemap_name = 'routemap_red_segment'
        self.bgp_communities = '100:200'
        self.vr_subnet_mask = self.drive_data['subnetmasks']
        self.vr3_nexthop = self.drive_data['nexthops'][0]
        self.vr6_nexthop = self.drive_data['nexthops'][2]
        self.vrs_name = [self.drive_data['vrnames'][2], self.drive_data['vrnames'][5]]
        self.vrs = createSpecificVRInfo(self.vrs_name)
        self.org_maps = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.appliance_b)
        self.bgp_in_maps_orig = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.appliance_b)

    def test_07_subnet_share_routemap_match_any_protocol_with_prefix_ospftag_bgpcomm_vrf(self):

        self.init()

        routemap_red_segment_prefix_ospftag_bgp_comm = {self.routemap_name: {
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

        routemap_red_segment_any = {self.routemap_name: {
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
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, bgp_in_maps, self.appliance_b)
        time.sleep(30)

        self.step.genStep('Add static routes on the vr 6')
        self.addStaticRouteOnVR(self.vrs[1]['vr_sess'], self.vr6_static_rts[0].split('/')[0], self.vr_subnet_mask[0], self.vr6_nexthop, self.ospf_default_route_tag)

        self.step.genStep('Add static routes on the vr 3')
        self.addStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr3_static_rts[0].split('/')[0], self.vr_subnet_mask[0], self.vr3_nexthop)

        self.step.genStep('Add a new route map "routemap_red_segment" prefix, ospftag, bgp communities in match criteria with source protocol any and assign it to the red segment on Appliance B')
        self.addRouteMap(routemap_red_segment_prefix_ospftag_bgp_comm, self.appliance_b, str(self.red_segment_id))
        self.step.genStep('Verify routes with prefix, ospftag, bgp communities match criteria %s %s %s on SDWAN fabric on red VRF.' % (self.expected_prefix_ip1, self.ospf_default_route_tag, self.bgp_communities))
        expected_data = []
        result = self.verifyRoutes(self.appliance_a, str(self.red_segment_id), expected_data, learned_ospf=True, learned_bgp=True, nEntries=0)
        assert_true(result, "Validation of prefix, ospftag, bgp communities in match criteria with source protocol any in routemap is failed")

        self.step.genStep('Add a new route map "routemap_red_segment" source protocol any and assign it to the red segment on Appliance B')
        self.addRouteMap(routemap_red_segment_any, self.appliance_b, str(self.red_segment_id))
        self.step.genStep('Verify routes with any source protocol match criteria on SDWAN fabric on red VRF.')
        expected_data = [{'prefix': self.expected_prefix_ip1, 'community': self.bgp_communities}, {'prefix': self.expected_prefix_ip2, 'routeTag': self.ospf_default_route_tag}]
        result = self.verifyRoutes(self.appliance_a, str(self.red_segment_id), expected_data, learned_ospf=True, learned_bgp=True)
        assert_true(result, "Validation of prefix, ospftag, bgp communities in match criteria with source protocol any in routemap is failed")

    def tearDown(self):

        try:
            self.step.genStep('Delete the added maps.')
            self.step.genStep('Unassign the route map "routemap_red_segment" from the Red segment and remove the route map on Appliance B')
            system = applianceGetByIndex(RestURL.SYSTEM, self.appliance_b)
            system['auto_subnet']['vrf'][str(self.red_segment_id)]['rtmap_to_subshare'] = str(list(self.org_maps.keys())[0])
            appliancePostByIndex(RestURL.SYSTEM, system, self.appliance_b)
            appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.org_maps, self.appliance_b)
            self.step.genStep('Remove static routes on the vr 6')
            self.restoreStaticRouteOnVR(self.vrs[1]['vr_sess'], self.vr6_static_rts[0].split('/')[0], self.vr_subnet_mask[0], self.vr6_nexthop)
            self.step.genStep('Remove static routes on the vr 3')
            self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr3_static_rts[0].split('/')[0], self.vr_subnet_mask[0], self.vr3_nexthop)
            self.step.genStep('updating bgp route map with default data')
            appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.bgp_in_maps_orig, self.appliance_b)

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
