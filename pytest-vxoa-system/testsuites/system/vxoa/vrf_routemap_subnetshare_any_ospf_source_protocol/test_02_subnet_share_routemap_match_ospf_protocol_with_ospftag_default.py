import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_any_ospf,
    pytest.mark.test_02_subnet_share_routemap_match_ospf_protocol_with_ospftag_default
]
class TestSubnetShareRouteMapMatchOspfProtocolWithOspftagDefault(VxoaSubnetShareRouteMapAnyOspfVrfTemp, TestCase):
    """
    VXOA-58542: Testcase to Verify that add/modify/delete OSPF route tag with source protocol OSPF in route map match criteria works with default vrf.
    author: gboga
    """

    def init(self):
        self.vr5_static_rts = self.drive_data['vr5_static_routes']
        self.expected_prefix_ip1 = self.vr5_static_rts[0]
        self.expected_prefix_ip2 = self.vr5_static_rts[1]
        self.expected_ospf_tag = '100'
        self.expected_ospf_tag_set = '200'
        self.tags = ['1420', '1422']
        self.ospf_default_route_tag = self.tags[0]
        self.ospf_default_route_tag_second = self.tags[1]
        self.appliance_a = 'a'
        self.appliance_b = 'b'
        self.routemap_name = 'routemap_default_segment'
        self.ospf_metric = '500'
        self.org_maps = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.appliance_a)
        self.vr_subnet_mask = self.drive_data['subnetmasks']
        self.vr5_nexthop = self.drive_data['nexthops'][3]
        self.vrs_name = [self.drive_data['vrnames'][4]]
        self.vrs = createSpecificVRInfo(self.vrs_name)

    def test_02_subnet_share_routemap_match_ospf_protocol_with_ospftag_default(self):

        self.init()

        routemap_default_segment_set = {self.routemap_name: {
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

        routemap_default_segment_modify = {self.routemap_name: {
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

        routemap_default_segment_remove = {self.routemap_name: {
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

        routemap_default_segment_multiple_rules = {self.routemap_name: {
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

        self.step.genStep('Add static routes on the vr 5')
        for i in range(len(self.vr5_static_rts)):
            self.addStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr5_static_rts[i].split('/')[0], self.vr_subnet_mask[i], self.vr5_nexthop, self.tags[i])

        self.step.genStep('Add a new route map "routemap_default_segment" with setting OSPF Tag and assign it to the default segment on Appliance A')
        self.addRouteMap(routemap_default_segment_set, self.appliance_a, str(self.default_segment_id))
        self.step.genStep('Verify OSPF routes set OSPF tag with %s on SDWAN fabric on default VRF.' % self.expected_ospf_tag_set)
        expected_data = [{'routeTag': self.expected_ospf_tag_set}]
        result = self.verifyRoutes(self.appliance_b, str(self.default_segment_id), expected_data, learned_ospf=True, allEntries=True)
        assert_true(result, "Validation of setting OSPF route tag with source protocol OSPF in routmap is failed")

        self.step.genStep('Add a new route map "routemap_default_segment" by changing OSPF Tag in set and assign it to the default segment on Appliance A')
        self.addRouteMap(routemap_default_segment_modify, self.appliance_a, str(self.default_segment_id))
        self.step.genStep('Verify OSPF routes modified OSPF tag with %s on SDWAN fabric on default VRF.' % self.expected_ospf_tag)
        expected_data = [{'routeTag': self.expected_ospf_tag, 'metric': self.ospf_metric}]
        result = self.verifyRoutes(self.appliance_b, str(self.default_segment_id), expected_data, learned_ospf=True, nEntries=1)
        assert_true(result, "Validation of modifying OSPF route tag with source protocol OSPF in routmap is failed")

        self.step.genStep('Add a new route map "routemap_default_segment" without setting OSPF Tag in set and assign it to the default segment on Appliance A')
        self.addRouteMap(routemap_default_segment_remove, self.appliance_a, str(self.default_segment_id))
        self.step.genStep('Verify OSPF routes set with default OSPF tag %s on SDWAN fabric on default VRF.' % self.ospf_default_route_tag)
        expected_data = [{'routeTag': self.ospf_default_route_tag}]
        result = self.verifyRoutes(self.appliance_b, str(self.default_segment_id), expected_data, learned_ospf=True, nEntries=1)
        assert_true(result, "Validation of removing OSPF route tag with source protocol OSPF in routmap is failed")

        self.step.genStep('Add a new route map "routemap_default_segment" with multiple rules and different OSPF Tag in set and assign it to the default segment on Appliance A')
        self.addRouteMap(routemap_default_segment_multiple_rules, self.appliance_a, str(self.default_segment_id))
        self.step.genStep('Verify OSPF routes set with default OSPF tag %s %s on SDWAN fabric on default VRF.' % (self.expected_ospf_tag, self.expected_ospf_tag_set))
        expected_data = [{'prefix': self.expected_prefix_ip1, 'routeTag': self.expected_ospf_tag}, {'prefix': self.expected_prefix_ip2, 'routeTag': self.expected_ospf_tag_set}]
        result = self.verifyRoutes(self.appliance_b, str(self.default_segment_id), expected_data, nEntries=2, learned_ospf=True)
        assert_true(result, "Validation of multiple rules with different OSPF route tag with source protocol OSPF in routmap is failed")

    def tearDown(self):

        try:
            self.step.genStep('Delete the added maps.')
            self.step.genStep('Unassign the route map "routemap_red_segment" from the Default segment and remove the route map on Appliance A')
            system = applianceGetByIndex(RestURL.SYSTEM, self.appliance_a)
            system['auto_subnet']['vrf'][str(self.default_segment_id)]['rtmap_to_subshare'] = str(list(self.org_maps.keys())[0])
            appliancePostByIndex(RestURL.SYSTEM, system, self.appliance_a)
            appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.org_maps, self.appliance_a)
            self.step.genStep('Remove static routes on the vr 5')
            for i in range(len(self.vr5_static_rts)):
                self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr5_static_rts[i].split('/')[0], self.vr_subnet_mask[i], self.vr5_nexthop)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
