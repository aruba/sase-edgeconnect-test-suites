import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_any_ospf,
    pytest.mark.test_09_bgp_advertise_receive_cli_commands_validation_vrf
]
class TestBgpAdvertiseReceiveCliCommandsValidationVRF(VxoaSubnetShareRouteMapAnyOspfVrfTemp, TestCase):
    """
    VXOA-58548:  Testcase to Verify BGP new CLI commands with vrf.
                 sh bgp segment 1 neighbor <redacted-ip> routes
                 sh bgp segment 1 neighbor <redacted-ip> received-routes
                 sh bgp segment 1 neighbor <redacted-ip> advertised-routes
    author: gboga
    """

    def init(self):

        self.vr6_static_rts = self.drive_data['vr6_static_routes']
        self.advertise_route = self.vr6_static_rts[0]
        self.vr_static_route = (lab_credentials.get('ip_1095'))
        self.vr_nexthop = self.drive_data['nexthops'][0] #'<redacted-ip>'
        self.sp_static_ip = (lab_credentials.get('ip_2374') + '/32')
        self.vr_received_route = 'i ' + self.sp_static_ip
        self.sp_received_route = self.vr_static_route + "/32"
        self.neighbor = self.drive_data['neighbors'][0]  #'<redacted-ip>'
        self.advertise_routes = 'advertised-routes'
        self.received_routes = 'received-routes'
        self.accepted_routes = 'routes'
        self.vr_subnet_mask = self.drive_data['subnetmasks']
        self.vr6_nexthop = self.drive_data['nexthops'][2]
        self.vrs_name = [self.drive_data['vrnames'][2], self.drive_data['vrnames'][5]]
        self.vrs = createSpecificVRInfo(self.vrs_name)

    def test_09_bgp_advertise_receive_cli_commands_validation_vrf(self):

        self.init()
        self.step.genStep('Enable soft reconfiguration on Appliance')
        self.allspsessions[1].execute("bgp segment " + str(self.red_segment_id) + " neighbor " + self.neighbor + " soft-reconfiguration")
        time.sleep(10)
        self.step.genStep('Add static routes on the vr 6')
        self.addStaticRouteOnVR(self.vrs[1]['vr_sess'], self.vr6_static_rts[0].split('/')[0], self.vr_subnet_mask[0], self.vr6_nexthop)

        self.step.genStep('Add static route on the sp and validate advertise route command on sp and check route present in vr')
        self.addStaticRoute(self.allspsessions[1], self.sp_static_ip, self.red_segment)
        time.sleep(10)
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.advertise_routes, self.advertise_route, is_routepresent=True)
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.advertise_routes, self.sp_static_ip, is_routepresent=True)
        self.validate_route_on_vr(self.vrs[0]['vr_sess'], self.vr_received_route, is_routepresent=True)
        self.step.genStep('Remove static route from the sp and validate advertise route on sp and check route removed from vr')
        self.restoreStaticRoute(self.allspsessions[1], self.sp_static_ip, self.red_segment)
        time.sleep(120)
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.advertise_routes, self.sp_static_ip)
        self.validate_route_on_vr(self.vrs[0]['vr_sess'], self.vr_received_route)

        self.step.genStep('Add static route on the vr and validate received and accepted route commands on sp')
        self.addStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr_static_route, self.vr_subnet_mask[0], self.vr_nexthop)
        time.sleep(10)
        self.step.genStep('Validate bgp received route cli command')
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.received_routes, self.sp_received_route, is_routepresent=True)
        self.step.genStep('Validate bgp accepted route cli command')
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.accepted_routes, self.sp_received_route, is_routepresent=True)

        self.step.genStep('Remove static route from the vr and validate received and accepted route commands on sp')
        self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr_static_route, self.vr_subnet_mask[0], self.vr_nexthop)
        time.sleep(120)
        self.step.genStep('Validate bgp received route cli command')
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.received_routes, self.sp_received_route)
        self.step.genStep('Validate bgp accepted route cli command')
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.accepted_routes, self.sp_received_route)

    def tearDown(self):

        self.step.genStep("teardown")
        self.step.genStep('Disable soft reconfiguration on Appliance')
        self.allspsessions[1].execute("no bgp segment " + str(self.red_segment_id) + " neighbor " + self.neighbor + " soft-reconfiguration")
        self.restoreStaticRoute(self.allspsessions[1], self.sp_static_ip, self.red_segment)
        self.restoreStaticRouteOnVR(self.vrs[0]['vr_sess'], self.vr_static_route, self.vr_subnet_mask[0], self.vr_nexthop)
        self.step.genStep('Remove static routes on the vr 6')
        self.restoreStaticRouteOnVR(self.vrs[1]['vr_sess'], self.vr6_static_rts[0].split('/')[0], self.vr_subnet_mask[0], self.vr6_nexthop)