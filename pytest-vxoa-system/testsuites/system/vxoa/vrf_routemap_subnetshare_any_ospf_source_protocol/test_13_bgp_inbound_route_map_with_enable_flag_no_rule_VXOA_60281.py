import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import copy


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_any_ospf,
    pytest.mark.test_13_bgp_inbound_route_map_with_enable_flag_no_rule_VXOA_60281
]
class TestBgpInboundRouteMapWithEnableFlagNoRuleVxoa60281(VxoaSubnetShareRouteMapAnyOspfVrfTemp, TestCase):
    """
    VXOA-60471:  BGP Inbound Route Map 'Enable' flag is broken
                 sh bgp segment 1 neighbor <redacted-ip> routes
                 sh bgp segment 1 neighbor <redacted-ip> received-routes
                 sh bgp segment 1 neighbor <redacted-ip> advertised-routes
    author: gboga
    """

    def init(self):

        self.vr_static_route_1 = (lab_credentials.get('ip_1095'))
        self.vr_nexthop = self.drive_data['nexthops'][0] #'<redacted-ip>'
        self.vr_static_route_2 = (lab_credentials.get('ip_2374'))
        self.sp_received_route_1 = self.vr_static_route_1 + "/32"
        self.sp_received_route_2 = self.vr_static_route_2 + "/32"
        self.neighbor = self.drive_data['neighbors'][0]  #'<redacted-ip>'
        self.received_routes = 'received-routes'
        self.accepted_routes = 'routes'
        self.vr_subnet_mask = self.drive_data['subnetmasks']
        self.vrs_name = [self.drive_data['vrnames'][2]]
        self.vrs = createSpecificVRInfo(self.vrs_name)
        self.appliance_b = 'b'
        self.deny = 'deny'
        self.permit = 'permit'
        self.bgp_in_maps_orig = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.appliance_b)

    def test_13_bgp_inbound_route_map_with_enable_flag_no_rule_VXOA_60281(self):

        self.init()
        self.step.genStep('Enable soft reconfiguration on Appliance')
        self.allspsessions[1].execute("bgp segment " + str(self.red_segment_id) + " neighbor " + self.neighbor + " soft-reconfiguration")
        time.sleep(10)

        bgp_in_maps = copy.deepcopy(self.bgp_in_maps_orig)
        bgp_in_maps['default_rtmap_bgp_inbound_br']['prio']['65535']['match']['prefix'] = self.sp_received_route_1
        bgp_in_maps['default_rtmap_bgp_inbound_br']['prio']['65535']['set']['action'] = self.deny
        bgp_in_maps['default_rtmap_bgp_inbound_br']['prio']['65535']['set']['enabled'] = True
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, bgp_in_maps, self.appliance_b)
        time.sleep(30)

        self.step.genStep('Add static route on the vr and validate received and accepted route commands on sp')
        self.addStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr_static_route_1, self.vr_subnet_mask[0], self.vr_nexthop)
        self.addStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr_static_route_2, self.vr_subnet_mask[0], self.vr_nexthop)
        time.sleep(60)
        self.step.genStep('Validate bgp received route cli command')
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.received_routes, self.sp_received_route_1, is_routepresent=True)
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.received_routes, self.sp_received_route_2, is_routepresent=True)
        self.step.genStep('Validate bgp accepted route cli command')
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.accepted_routes, self.sp_received_route_1)
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.accepted_routes, self.sp_received_route_2)

        bgp_in_maps = copy.deepcopy(self.bgp_in_maps_orig)
        bgp_in_maps['default_rtmap_bgp_inbound_br']['prio']['65535']['match']['prefix'] = self.sp_received_route_1
        bgp_in_maps['default_rtmap_bgp_inbound_br']['prio']['65535']['set']['action'] = self.permit
        bgp_in_maps['default_rtmap_bgp_inbound_br']['prio']['65535']['enabled'] = True
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, bgp_in_maps, self.appliance_b)
        time.sleep(30)

        self.step.genStep('Validate bgp accepted route cli command')
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.accepted_routes, self.sp_received_route_1, is_routepresent=True)
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.accepted_routes, self.sp_received_route_2)

        bgp_in_maps = copy.deepcopy(self.bgp_in_maps_orig)
        bgp_in_maps['default_rtmap_bgp_inbound_br']['prio']['65535']['match']['prefix'] = self.sp_received_route_1
        bgp_in_maps['default_rtmap_bgp_inbound_br']['prio']['65535']['set']['action'] = self.permit
        bgp_in_maps['default_rtmap_bgp_inbound_br']['prio']['65535']['enabled'] = False
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, bgp_in_maps, self.appliance_b)
        time.sleep(30)

        self.step.genStep('Validate bgp accepted route cli command')
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.accepted_routes,self.sp_received_route_1)
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.accepted_routes,self.sp_received_route_2)

    def tearDown(self):

        self.step.genStep("teardown")
        self.step.genStep('Disable soft reconfiguration on Appliance')
        self.allspsessions[1].execute("no bgp segment " + str(self.red_segment_id) + " neighbor " + self.neighbor + " soft-reconfiguration")
        self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr_static_route_1, self.vr_subnet_mask[0], self.vr_nexthop)
        self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr_static_route_2, self.vr_subnet_mask[0], self.vr_nexthop)

        self.step.genStep('updating bgp route map with default data')
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.bgp_in_maps_orig, self.appliance_b)

        self.step.genStep('updating bgp route map with default data')
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.bgp_in_maps_orig, self.appliance_b)