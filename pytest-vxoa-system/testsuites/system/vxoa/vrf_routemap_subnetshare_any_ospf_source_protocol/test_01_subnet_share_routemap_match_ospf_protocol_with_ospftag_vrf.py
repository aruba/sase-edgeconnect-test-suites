import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_any_ospf,
    pytest.mark.test_01_subnet_share_routemap_match_ospf_protocol_with_ospftag_vrf
]
class TestSubnetShareRouteMapMatchOspfProtocolWithOspftagVRF(VxoaSubnetShareRouteMapAnyOspfVrfTemp, TestCase):
    """
    VXOA-58541: Testcase to Verify that add/modify/delete OSPF route tag with source protocol OSPF in route map match criteria works with vrf.
    author: gboga
    """

    def init(self):
        self.vr6_static_rts = self.drive_data['vr6_static_routes']
        self.expected_prefix_ip1 = self.vr6_static_rts[0]
        self.expected_prefix_ip2 = self.vr6_static_rts[1]
        self.tags = ['1410', '1412']
        self.expected_ospf_tag = '30'
        self.expected_ospf_tag_set = '50'
        self.ospf_default_route_tag = self.tags[0]
        self.ospf_default_route_tag_second = self.tags[1]
        self.appliance_a = 'a'
        self.appliance_b = 'b'
        self.routemap_name = 'routemap_red_segment'
        self.ospf_metric = '500'
        self.vr_subnet_mask = self.drive_data['subnetmasks']
        self.vr6_nexthop = self.drive_data['nexthops'][2]
        self.org_maps = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.appliance_b)
        self.vrs_name = [self.drive_data['vrnames'][5]]
        self.vrs = createSpecificVRInfo(self.vrs_name)

    def test_01_subnet_share_routemap_match_ospf_protocol_with_ospftag_vrf(self):

        self.init()

        routemap_red_segment_set = {self.routemap_name: {
            "self": self.routemap_name,
            "map_type": "subshare-out",
            "prio": {
                "10": {
                    "self": 10,
                    "comment": "",
                    "enabled": True,
                    "gms_marked": False,
                    "match": {
                        'src_proto': 'ospf'
                    },
                    "set": {
                        'action': 'permit',
                        'ospf_tag': self.expected_ospf_tag_set
                    }
                }
            }
        }
        }

        routemap_red_segment_modify = {self.routemap_name: {
            "self": self.routemap_name,
            "map_type": "subshare-out",
            "prio": {
                "10": {
                    "self": 10,
                    "comment": "",
                    "enabled": True,
                    "gms_marked": False,
                    "match": {
                        'ospf_tag': self.ospf_default_route_tag,
                        'prefix': self.expected_prefix_ip1,
                        'src_proto': 'ospf'
                    },
                    "set": {
                        'action': 'permit',
                        'ospf_tag': self.expected_ospf_tag,
                        'metric': self.ospf_metric
                    }
                }
            }
        }
        }

        routemap_red_segment_remove = {self.routemap_name: {
            "self": self.routemap_name,
            "map_type": "subshare-out",
            "prio": {
                "10": {
                    "self": 10,
                    "comment": "",
                    "enabled": True,
                    "gms_marked": False,
                    "match": {
                        'ospf_tag': self.ospf_default_route_tag,
                        'src_proto': 'ospf'
                    },
                    "set": {
                        'action': 'permit'
                    }
                }
            }
        }
        }

        routemap_red_segment_multiple_rules = {self.routemap_name: {
            "self": self.routemap_name,
            "map_type": "subshare-out",
            "prio": {
                "10": {
                    "self": 10,
                    "comment": "",
                    "enabled": True,
                    "gms_marked": False,
                    "match": {
                        'ospf_tag': self.ospf_default_route_tag,
                        'prefix': self.expected_prefix_ip1,
                        'src_proto': 'ospf'
                    },
                    "set": {
                        'action': 'permit',
                        'ospf_tag': self.expected_ospf_tag

                    }
                },
                "11": {
                    "self": 11,
                    "comment": "",
                    "enabled": True,
                    "gms_marked": False,
                    "match": {
                        'ospf_tag': self.ospf_default_route_tag_second,
                        'src_proto': 'ospf'
                    },
                    "set": {
                        'action': 'permit',
                        'ospf_tag': self.expected_ospf_tag_set
                    }
                }
            }
        }
        }

        self.step.genStep('Add static routes on the vr 6')
        for i in range(len(self.vr6_static_rts)):
            self.addStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr6_static_rts[i].split('/')[0], self.vr_subnet_mask[i], self.vr6_nexthop, self.tags[i])

        self.step.genStep('Add a new route map "routemap_red_segment" with setting OSPF Tag and assign it to the red segment on Appliance B')
        self.addRouteMap(routemap_red_segment_set, self.appliance_b, str(self.red_segment_id))
        self.step.genStep('Verify OSPF routes set OSPF tag with %s on SDWAN fabric on red VRF.' % self.expected_ospf_tag_set)
        expected_data = [{'routeTag': self.expected_ospf_tag_set}]
        result = self.verifyRoutes(self.appliance_a, str(self.red_segment_id), expected_data, learned_ospf=True, allEntries=True)
        assert_true(result, "Validation of setting OSPF route tag with source protocol OSPF in routmap is failed")

        self.step.genStep('Add a new route map "routemap_red_segment" by changing OSPF Tag in set and assign it to the red segment on Appliance B')
        self.addRouteMap(routemap_red_segment_modify, self.appliance_b, str(self.red_segment_id))
        self.step.genStep('Verify OSPF routes modified OSPF tag with %s on SDWAN fabric on red VRF.' % self.expected_ospf_tag)
        expected_data = [{'routeTag': self.expected_ospf_tag, 'metric': self.ospf_metric}]
        result = self.verifyRoutes(self.appliance_a, str(self.red_segment_id), expected_data, learned_ospf=True, nEntries=1)
        assert_true(result, "Validation of modifying OSPF route tag with source protocol OSPF in routmap is failed")

        self.step.genStep('Add a new route map "routemap_red_segment" without setting OSPF Tag in set and assign it to the red segment on Appliance B')
        self.addRouteMap(routemap_red_segment_remove, self.appliance_b, str(self.red_segment_id))
        self.step.genStep('Verify OSPF routes set with default OSPF tag %s on SDWAN fabric on red VRF.' % self.ospf_default_route_tag)
        expected_data = [{'routeTag': self.ospf_default_route_tag}]
        result = self.verifyRoutes(self.appliance_a, str(self.red_segment_id), expected_data, learned_ospf=True, nEntries=1)
        assert_true(result, "Validation of removing OSPF route tag with source protocol OSPF in routmap is failed")

        self.step.genStep('Add a new route map "routemap_red_segment" with multiple rules and different OSPF Tag in set and assign it to the red segment on Appliance B')
        self.addRouteMap(routemap_red_segment_multiple_rules, self.appliance_b, str(self.red_segment_id))
        self.step.genStep('Verify OSPF routes set with default OSPF tag %s %s on SDWAN fabric on red VRF.' % (self.expected_ospf_tag, self.expected_ospf_tag_set))
        expected_data = [{'prefix': self.expected_prefix_ip1, 'routeTag': self.expected_ospf_tag}, {'prefix': self.expected_prefix_ip2, 'routeTag': self.expected_ospf_tag_set}]
        result = self.verifyRoutes(self.appliance_a, str(self.red_segment_id), expected_data, nEntries=2, learned_ospf=True)
        assert_true(result, "Validation of multiple rules with different OSPF route tag with source protocol OSPF in routmap is failed")

    def tearDown(self):

        try:
            self.step.genStep('Delete the added maps.')
            self.step.genStep('Unassign the route map "routemap_red_segment" from the Red segment and remove the route map on Appliance B')
            system = applianceGetByIndex(RestURL.SYSTEM, self.appliance_b)
            system['auto_subnet']['vrf'][str(self.red_segment_id)]['rtmap_to_subshare'] = str(list(self.org_maps.keys())[0])
            appliancePostByIndex(RestURL.SYSTEM, system, self.appliance_b)
            appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.org_maps, self.appliance_b)
            self.step.genStep('Remove static routes on the vr 6')
            for i in range(len(self.vr6_static_rts)):
                self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr6_static_rts[i].split('/')[0], self.vr_subnet_mask[i], self.vr6_nexthop)

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
