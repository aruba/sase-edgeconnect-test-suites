import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import copy


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_any_ospf,
    pytest.mark.test_11_bgp_receive_routes_commands_validation_with_route_drop_inbound_rule_vrf
]
class TestBgpReceiveRoutesCommandsValidationWithRouteDropInboundRuleVRF(VxoaSubnetShareRouteMapAnyOspfVrfTemp, TestCase):
    """
    VXOA-60469:  Testcase to Verify BGP new CLI commands with vrf.\
                 Run CLI command "show bgp segment <segment_id> neighbor <neighbor_ip> received-routes"; verify it displays all the received routes from a defined neighbor.  This should include routes that are dropped by policy as well (for example, routes that are dropped by inbound route-map).
                 Configure Inbound route-map to deny few prefixes; show bgp segment <segment_id> neighbor <neighbor_ip> routes - verfiy it only displays routes that are permitted by policy (inbound route-map); it should not display deny routes/prefixes.
                 Configure Inbound route-map to deny few prefixes; show bgp segment <segment_id> neighbor <neighbor_ip> routes - verfiy it only displays routes that are permitted by policy (inbound route-map); it should not display deny routes/prefixes.
                 Configure Inbound route-map to allow all BGP routes/prefixes; show bgp segment <segment_id> neighbor <neighbor_ip> routes -  verify both commands shows same output (received-routes & routes).
                 Use TC6 abobe, and add more routes in peer; verify both CLI commands shows new learned routes.
                 sh bgp segment 1 neighbor <redacted-ip> routes
                 sh bgp segment 1 neighbor <redacted-ip> received-routes
                 sh bgp segment 1 neighbor <redacted-ip> advertised-routes
    author: gboga
    """

    def init(self):

        self.vr6_static_rts = self.drive_data['vr6_static_routes']
        self.advertise_route = self.vr6_static_rts[0]
        self.vr_static_route_1 = (lab_credentials.get('ip_1095'))
        self.vr_nexthop = self.drive_data['nexthops'][0] #'<redacted-ip>'
        self.vr_static_route_2 = (lab_credentials.get('ip_2374'))
        self.vr_static_route_3 = (lab_credentials.get('ip_2387'))
        self.sp_received_route_1 = self.vr_static_route_1 + "/32"
        self.sp_received_route_2 = self.vr_static_route_2 + "/32"
        self.sp_received_route_3 = self.vr_static_route_3 + "/32"
        self.neighbor = self.drive_data['neighbors'][0]  #'<redacted-ip>'
        self.received_routes = 'received-routes'
        self.accepted_routes = 'routes'
        self.vr_subnet_mask = self.drive_data['subnetmasks']
        self.vr6_nexthop = self.drive_data['nexthops'][2]
        self.vrs_name = [self.drive_data['vrnames'][2], self.drive_data['vrnames'][5]]
        self.vrs = createSpecificVRInfo(self.vrs_name)
        self.appliance_b = 'b'
        self.deny = 'deny'
        self.permit = 'permit'
        self.bgp_in_maps_orig = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.appliance_b)

    def test_11_bgp_receive_routes_commands_validation_with_route_drop_inbound_rule_vrf(self):

        self.init()
        self.step.genStep('Enable soft reconfiguration on Appliance')
        self.allspsessions[1].execute("bgp segment " + str(self.red_segment_id) + " neighbor " + self.neighbor + " soft-reconfiguration")
        time.sleep(10)

        bgp_in_maps = copy.deepcopy(self.bgp_in_maps_orig)
        bgp_in_maps['default_rtmap_bgp_inbound_br']['prio']['65535']['match']['prefix'] = self.sp_received_route_1 + "|" + self.sp_received_route_2
        bgp_in_maps['default_rtmap_bgp_inbound_br']['prio']['65535']['set']['action'] = self.deny
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, bgp_in_maps, self.appliance_b)
        time.sleep(60)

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
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, bgp_in_maps, self.appliance_b)
        time.sleep(60)

        self.step.genStep('Validate bgp received route cli command')
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.received_routes, self.sp_received_route_1, is_routepresent=True)
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.received_routes, self.sp_received_route_2, is_routepresent=True)
        self.step.genStep('Validate bgp accepted route cli command')
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.accepted_routes, self.sp_received_route_1, is_routepresent=True)
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.accepted_routes, self.sp_received_route_2)

        bgp_in_maps = copy.deepcopy(self.bgp_in_maps_orig)
        bgp_in_maps['default_rtmap_bgp_inbound_br']['prio']['65535']['match']['prefix'] = ''
        bgp_in_maps['default_rtmap_bgp_inbound_br']['prio']['65535']['set']['action'] = self.permit
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, bgp_in_maps, self.appliance_b)
        time.sleep(60)
        self.step.genStep('Add static route on the vr and validate received and accepted route commands on sp')
        self.addStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr_static_route_3, self.vr_subnet_mask[0], self.vr_nexthop)

        self.step.genStep('Validate bgp received route cli command')
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.received_routes, self.sp_received_route_3, is_routepresent=True)
        self.step.genStep('Validate bgp accepted route cli command')
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.accepted_routes, self.sp_received_route_3, is_routepresent=True)

        self.step.genStep('Remove static route from the vr and validate received and accepted route commands on sp')
        self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr_static_route_1, self.vr_subnet_mask[0], self.vr_nexthop)
        self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr_static_route_2, self.vr_subnet_mask[0], self.vr_nexthop)
        self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr_static_route_3, self.vr_subnet_mask[0], self.vr_nexthop)
        time.sleep(120)
        self.step.genStep('Validate bgp received route cli command')
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.received_routes, self.sp_received_route_1)
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.received_routes, self.sp_received_route_2)
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.received_routes, self.sp_received_route_3)
        self.step.genStep('Validate bgp accepted route cli command')
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.accepted_routes, self.sp_received_route_1)
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.accepted_routes, self.sp_received_route_2)
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.accepted_routes, self.sp_received_route_3)

    def tearDown(self):

        self.step.genStep("teardown")
        self.step.genStep('Disable soft reconfiguration on Appliance')
        self.allspsessions[1].execute("no bgp segment " + str(self.red_segment_id) + " neighbor " + self.neighbor + " soft-reconfiguration")
        self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr_static_route_1, self.vr_subnet_mask[0], self.vr_nexthop)
        self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr_static_route_2, self.vr_subnet_mask[0], self.vr_nexthop)
        self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr_static_route_3, self.vr_subnet_mask[0], self.vr_nexthop)

        self.step.genStep('updating bgp route map with default data')
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.bgp_in_maps_orig, self.appliance_b)