import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_any_ospf,
    pytest.mark.test_04_subnet_share_routemap_match_any_protocol_with_prefix_ospftag_default
]
class TestSubnetShareRouteMapMatchAnyPorotcolWithPrefixOspftagDefault(VxoaSubnetShareRouteMapAnyOspfVrfTemp, TestCase):
    """
    VXOA-58544: Testcase toVerify that prefix,OSPF tag and metric with source protocol ANY in route map match criteria works with default vrf.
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
        self.vr5_nexthop = self.drive_data['nexthops'][3]
        self.appliance_a = 'a'
        self.appliance_b = 'b'
        self.routemap_name = 'routemap_default_segment'
        self.ospf_metric = '500'
        self.org_maps = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.appliance_a)
        self.vr_subnet_mask = self.drive_data['subnetmasks']
        self.vrs_name = [self.drive_data['vrnames'][4]]
        self.vrs = createSpecificVRInfo(self.vrs_name)

    def test_04_subnet_share_routemap_match_any_protocol_with_prefix_ospftag_default(self):

        self.init()

        routemap_default_segment_prefix = {self.routemap_name: {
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
                        'prefix': self.expected_prefix_ip1
                    },
                    "set": {
                        'action': 'permit'
                    }
                }
            }
        }
        }

        routemap_default_segment_ospftag = {self.routemap_name: {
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
                        'src_proto': 'proto_any'
                    },
                    "set": {
                        'action': 'permit'
                    }
                }
            }
        }
        }

        routemap_default_segment_prefix_ospftag = {self.routemap_name: {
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
                        'src_proto': 'proto_any'
                    },
                    "set": {
                        'action': 'permit',
                        'metric': self.ospf_metric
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
                        'src_proto': 'proto_any'
                    },
                    "set": {
                        'action': 'permit'
                    }
                },
                "11": {
                    "self": 11,
                    "comment": "",
                    "enabled": True,
                    "gms_marked": False,
                    "match": {
                        'prefix': self.expected_prefix_ip2,
                        'ospf_tag': self.ospf_default_route_tag_second,
                        'src_proto': 'proto_any'
                    },
                    "set": {
                        'action': 'permit'
                    }
                }
            }
        }
        }

        self.step.genStep('Add static routes on the vr 5')
        for i in range(len(self.vr5_static_rts)):
            self.addStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr5_static_rts[i].split('/')[0], self.vr_subnet_mask[i], self.vr5_nexthop, self.tags[i])

        self.step.genStep('Add a new route map "routemap_default_segment" prefix in match criteria with source protocol any and assign it to the default segment on Appliance A')
        self.addRouteMap(routemap_default_segment_prefix, self.appliance_a, str(self.default_segment_id))
        self.step.genStep('Verify routes with prefix match criteria %s on SDWAN fabric on default VRF.' % self.expected_prefix_ip1)
        expected_data = [{'prefix': self.expected_prefix_ip1}]
        result = self.verifyRoutes(self.appliance_b, str(self.default_segment_id), expected_data, learned_ospf=True, nEntries=1)
        assert_true(result, "Validation of prefix in match criteria with source protocol any in routemap is failed")

        self.step.genStep('Add a new route map "routemap_default_segment" OSPF Tag in match criteria with source protocol any and assign it to the default segment on Appliance A')
        self.addRouteMap(routemap_default_segment_ospftag, self.appliance_a, str(self.default_segment_id))
        self.step.genStep('Verify routes modified OSPF tag with %s on SDWAN fabric on default VRF.' % self.ospf_default_route_tag)
        expected_data = [{'routeTag': self.ospf_default_route_tag}]
        result = self.verifyRoutes(self.appliance_b, str(self.default_segment_id), expected_data, learned_ospf=True, nEntries=1)
        assert_true(result, "Validation of OSPF Tag in match criteria with source protocol any in routemap is failed")

        self.step.genStep('Add a new route map "routemap_red_segment" prefix, OSPF Tag in match criteria and metric set with source protocol any and assign it to the default segment on Appliance A')
        self.addRouteMap(routemap_default_segment_prefix_ospftag, self.appliance_a, str(self.default_segment_id))
        self.step.genStep('Verify OSPF routes set with default OSPF tag %s on SDWAN fabric on default VRF.' % self.ospf_default_route_tag)
        expected_data = [{'prefix': self.expected_prefix_ip1, 'routeTag': self.ospf_default_route_tag, 'metric': self.ospf_metric}]
        result = self.verifyRoutes(self.appliance_b, str(self.default_segment_id), expected_data, learned_ospf=True, nEntries=1)
        assert_true(result, "Validation of prefix, OSPF Tag in match criteria metric set with source protocol any in routmap is failed")

        self.step.genStep('Add a new route map "routemap_default_segment" with multiple rules and different prefix and OSPF Tag in match criteria with source protocol any and assign it to the default segment on Appliance A')
        self.addRouteMap(routemap_default_segment_multiple_rules, self.appliance_a, str(self.red_segment_id))
        self.step.genStep('Verify OSPF routes match criteria with prefix and default OSPF tag %s %s on SDWAN fabric on default VRF.' % (self.ospf_default_route_tag, self.ospf_default_route_tag_second))
        expected_data = [{'prefix': self.expected_prefix_ip1, 'routeTag': self.ospf_default_route_tag}, {'prefix': self.expected_prefix_ip2, 'routeTag': self.ospf_default_route_tag_second}]
        result = self.verifyRoutes(self.appliance_b, str(self.default_segment_id), expected_data, nEntries=2, learned_ospf=True)
        assert_true(result,"Validation of multiple rules with different prefix and OSPF tag with source protocol ANY in routmap is failed")

    def tearDown(self):

        try:
            self.step.genStep('Delete the added maps.')
            self.step.genStep('Unassign the route map "routemap_default_segment" from the default segment and remove the route map on Appliance A')
            system = applianceGetByIndex(RestURL.SYSTEM, self.appliance_a)
            system['auto_subnet']['vrf'][str(self.default_segment_id)]['rtmap_to_subshare'] = str(list(self.org_maps.keys())[0])
            appliancePostByIndex(RestURL.SYSTEM, system, self.appliance_a)
            appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.org_maps, self.appliance_a)
            self.step.genStep('Remove static routes on the vr 5')
            for i in range(len(self.vr5_static_rts)):
                self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr5_static_rts[i].split('/')[0], self.vr_subnet_mask[i], self.vr5_nexthop)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
