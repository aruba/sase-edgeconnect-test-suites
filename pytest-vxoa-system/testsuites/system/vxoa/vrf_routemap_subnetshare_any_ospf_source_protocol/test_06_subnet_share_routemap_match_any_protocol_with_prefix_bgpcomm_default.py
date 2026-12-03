import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_any_ospf,
    pytest.mark.test_06_subnet_share_routemap_match_any_protocol_with_prefix_bgpcomm_default
]
class TestSubnetShareRouteMapMatchAnyPorotcolWithPrefixBgpCommDefault(VxoaSubnetShareRouteMapAnyOspfVrfTemp, TestCase):
    """
    VXOA-58546: Testcase to Verify that prefix, bgp communities with source protocol ANY in route map match criteria works with default vrf.
    author: gboga
    """

    def init(self):
        self.vr1_static_rts = self.drive_data['vr1_static_routes']
        self.expected_prefix_ip1 = self.vr1_static_rts[0]
        self.appliance_a = 'a'
        self.appliance_b = 'b'
        self.routemap_name = 'routemap_default_segment'
        self.bgp_communities = '300:400'
        self.vr_subnet_mask = self.drive_data['subnetmasks']
        self.vr1_nexthop = self.drive_data['nexthops'][1]
        self.org_maps = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.appliance_a)
        self.vrs_name = [self.drive_data['vrnames'][0]]
        self.vrs = createSpecificVRInfo(self.vrs_name)
        self.bgp_in_maps_orig = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.appliance_a)

    def test_06_subnet_share_routemap_match_any_protocol_with_prefix_bgpcomm_default(self):

        self.init()

        routemap_default_segment_bgp_comm = {self.routemap_name: {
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

        routemap_default_segment_prefix_bgp_comm = {self.routemap_name: {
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
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, bgp_in_maps, self.appliance_a)
        time.sleep(30)

        self.step.genStep('Add static routes on the vr 1')
        for i in range(len(self.vr1_static_rts)):
            self.addStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr1_static_rts[i].split('/')[0], self.vr_subnet_mask[i], self.vr1_nexthop)

        self.step.genStep('Add a new route map "routemap_default_segment" bgp communities in match criteria with source protocol any and assign it to the default segment on Appliance A')
        self.addRouteMap(routemap_default_segment_bgp_comm, self.appliance_a, str(self.default_segment_id))
        self.step.genStep('Verify routes with bgp communities in match criteria %s on SDWAN fabric on default VRF.' % self.bgp_communities)
        expected_data = [{'community': self.bgp_communities}]
        result = self.verifyRoutes(self.appliance_b, str(self.default_segment_id), expected_data, learned_bgp=True, allEntries=True)
        assert_true(result, "Validation of bgp communities in match criteria with source protocol any in routemap is failed")

        self.step.genStep('Add a new route map "routemap_default_segment" prefix and bgpcommunities in match criteria with source protocol any and assign it to the default segment on Appliance A')
        self.addRouteMap(routemap_default_segment_prefix_bgp_comm, self.appliance_a, str(self.default_segment_id))
        self.step.genStep('Verify routes prefix and bgpcommunities with %s %s on SDWAN fabric on default VRF.' % (self.expected_prefix_ip1, self.bgp_communities))
        expected_data = [{'community': self.bgp_communities, 'prefix': self.expected_prefix_ip1}]
        result = self.verifyRoutes(self.appliance_b, str(self.default_segment_id), expected_data, learned_bgp=True, nEntries=1)
        assert_true(result, "Validation of prefix and bgpcommunities in match criteria with source protocol any in routemap is failed")

    def tearDown(self):

        try:
            self.step.genStep('Delete the added maps.')
            self.step.genStep('Unassign the route map "routemap_default_segment" from the default segment and remove the route map on Appliance A')
            system = applianceGetByIndex(RestURL.SYSTEM, self.appliance_a)
            system['auto_subnet']['vrf'][str(self.default_segment_id)]['rtmap_to_subshare'] = str(list(self.org_maps.keys())[0])
            appliancePostByIndex(RestURL.SYSTEM, system, self.appliance_a)
            appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.org_maps, self.appliance_a)
            self.step.genStep('Remove static routes on the vr 1')
            for i in range(len(self.vr1_static_rts)):
                self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr1_static_rts[i].split('/')[0], self.vr_subnet_mask[i], self.vr1_nexthop)
            self.step.genStep('updating bgp route map with default data')
            appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.bgp_in_maps_orig, self.appliance_a)

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
