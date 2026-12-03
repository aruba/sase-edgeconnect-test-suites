import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_any_ospf,
    pytest.mark.test_05_subnet_share_routemap_match_any_protocol_with_prefix_bgpcomm_vrf
]
class TestSubnetShareRouteMapMatchAnyPorotcolWithPrefixBgpCommVRF(VxoaSubnetShareRouteMapAnyOspfVrfTemp, TestCase):
    """
    VXOA-58545: Testcase to Verify that prefix, bgp communities with source protocol ANY in route map match criteria works with vrf.
    author: gboga
    """

    def init(self):
        self.vr3_static_rts = self.drive_data['vr3_static_routes']
        self.expected_prefix_ip1 = self.vr3_static_rts[0]
        self.appliance_a = 'a'
        self.appliance_b = 'b'
        self.routemap_name = 'routemap_red_segment'
        self.bgp_communities = '100:200'
        self.vr_subnet_mask = self.drive_data['subnetmasks']
        self.vr3_nexthop = self.drive_data['nexthops'][0]
        self.org_maps = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.appliance_b)
        self.vrs_name = [self.drive_data['vrnames'][2]]
        self.vrs = createSpecificVRInfo(self.vrs_name)
        self.bgp_in_maps_orig = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.appliance_b)

    def test_05_subnet_share_routemap_match_any_protocol_with_prefix_bgpcomm_vrf(self):

        self.init()

        routemap_red_segment_bgp_comm = {self.routemap_name: {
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
                        'comm_flt': self.bgp_communities
                    },
                    "set": {
                        'action': 'permit'
                    }
                }
            }
        }
        }

        routemap_red_segment_prefix_bgp_comm = {self.routemap_name: {
            "self": self.routemap_name,
            "map_type": "subshare-out",
            "prio": {
                "10": {
                    "self": 10,
                    "comment": "",
                    "enabled": True,
                    "gms_marked": False,
                    "match": {
                        'comm_flt': self.bgp_communities,
                        'prefix': self.expected_prefix_ip1,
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

        self.step.genStep('Add static routes on the vr 3')
        for i in range(len(self.vr3_static_rts)):
            self.addStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr3_static_rts[i].split('/')[0], self.vr_subnet_mask[i], self.vr3_nexthop)

        self.step.genStep('Add a new route map "routemap_red_segment" bgp communities in match criteria with source protocol any and assign it to the red segment on Appliance B')
        self.addRouteMap(routemap_red_segment_bgp_comm, self.appliance_b, str(self.red_segment_id))
        self.step.genStep('Verify routes with bgp communities match criteria %s on SDWAN fabric on red VRF.' % self.bgp_communities)
        expected_data = [{'community': self.bgp_communities}]
        result = self.verifyRoutes(self.appliance_a, str(self.red_segment_id), expected_data, learned_bgp=True, allEntries=True)
        assert_true(result, "Validation of bgp communities in match criteria with source protocol any in routemap is failed")

        self.step.genStep('Add a new route map "routemap_red_segment" prefix and bgpcommunities in match criteria with source protocol any and assign it to the red segment on Appliance B')
        self.addRouteMap(routemap_red_segment_prefix_bgp_comm, self.appliance_b, str(self.red_segment_id))
        self.step.genStep('Verify routes prefix and bgpcommunities with %s %s on SDWAN fabric on red VRF.' % (self.expected_prefix_ip1, self.bgp_communities))
        expected_data = [{'community': self.bgp_communities, 'prefix': self.expected_prefix_ip1}]
        result = self.verifyRoutes(self.appliance_a, str(self.red_segment_id), expected_data, learned_bgp=True, nEntries=1)
        assert_true(result, "Validation of prefix and bgpcommunities in match criteria with source protocol any in routemap is failed")

    def tearDown(self):

        try:
            self.step.genStep('Delete the added maps.')
            self.step.genStep('Unassign the route map "routemap_red_segment" from the Red segment and remove the route map on Appliance B')
            system = applianceGetByIndex(RestURL.SYSTEM, self.appliance_b)
            system['auto_subnet']['vrf'][str(self.red_segment_id)]['rtmap_to_subshare'] = str(list(self.org_maps.keys())[0])
            appliancePostByIndex(RestURL.SYSTEM, system, self.appliance_b)
            appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.org_maps, self.appliance_b)
            self.step.genStep('Remove static routes on the vr 3')
            for i in range(len(self.vr3_static_rts)):
                self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr3_static_rts[i].split('/')[0], self.vr_subnet_mask[i], self.vr3_nexthop)
            self.step.genStep('updating bgp route map with default data')
            appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.bgp_in_maps_orig, self.appliance_b)

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
