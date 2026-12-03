import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_22_vrf_non_default_subsh_map_for_default_vrf
]
class Test22VrfNonDefaultSubshMapForDefaultVrf(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Verify subnet sharing different source protocol routes using non-default subnet share map for vrf Default.
    VXOA-56437	Testcase to verify using non default subnet share map for default vrf
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr, self.sp1_intf_to_blue_vrf_vr]
        self.vrfs = [self.default_vrf, self.red_vrf, self.blue_vrf]
        self.zones = ["Default", "Default", "Default"]

    def test_22_vrf_non_default_subsh_map_for_default_vrf(self):
        #self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        #self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces

        # Enable SubnetSharing per vrf and use respective rtmap for each vrf
        self.step.genStep("Enable SubnetSharing per vrf and use respective rtmap for each vrf")
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.vrfs[0], rtmap_to_subsh=self.rtmap_red)

        # Create static route in vrfs Default
        self.step.genStep("Create static route in vrf %s" % self.default_vrf)
        self.create_static_route(self.sp1, subnet=self.static_route_prefix, vrf=self.default_vrf)

        ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_vrf_lan_intfs[self.default_vrf])
        lan_subnet = self.derive_nw_from_ip_mask(ip=ip, mask=mask)

        for action in ['permit', 'deny']:
            # Create/update route map to associate with default segment
            self.step.genStep("Create/update non-default route-map to %s src protocol 'local'" % action)
            self.add_redistribution_map(self.sp1, self.rtmap_red, map_type="subshare-out", prio=10, src_proto='local', action=action)
            time.sleep(30)
            if action == 'permit':
                self.step.genStep("Verify the routes that should be found on remote peer %s in vrf %s" % (self.sp2['name'], self.default_vrf))
                subnet_list = [lan_subnet] + [self.sp1_lo0_ip + "/" + self.sp1_lo0_mask] + self.sp1_wan_subnets
                for subnet in subnet_list:
                    for i in range(5):
                        subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.default_vrf)
                        if subnet_found:
                            break
                        time.sleep(10)
                    assert_true(subnet_found, "Subnet %s not found in vrf %s on remote peer %s" % (subnet, self.default_vrf, self.sp2['name']))
            else:
                self.step.genStep("Verify the routes that should not be found on remote peer %s in vrf %s" % (
                                                   self.sp2['name'], self.default_vrf))
                not_to_be_found_subnet_list = [lan_subnet] + [self.sp1_lo0_ip + "/" + self.sp1_lo0_mask] + self.sp1_wan_subnets
                for subnet in not_to_be_found_subnet_list:
                    for i in range(5):
                        subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.default_vrf)
                        if not subnet_found:
                            break
                        time.sleep(10)
                    assert_false(subnet_found, "Subnet %s found in vrf %s on remote peer %s" % (
                             subnet, self.default_vrf, self.sp2['name']))

    def tearDown(self):
        self.step.genStep("Delete static routes in vrf %s" % self.default_vrf)
        self.delete_static_routes(self.sp1, vrf=self.default_vrf)
        self.step.genStep("Remove redistribution map")
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_red)
