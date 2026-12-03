import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_21_vrf_prefix_filtering_src_proto_local_static_tc02
]
class Test21VrfPrefixFilteringSrcProtoLocalStaticTC02(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Disable "Automatically advertise local LAN subnets" in vrf Default
    Create a static route for say prefix A in vrf Default
    Subnet share route map is set to allow for source protocol "Local/Static"  in vrf Default
    Verify LAN subnet is not advertised to remote peer in vrf Default but static route prefix A is advertised
    Now, create LANX.10 and LANX.20 interfaces in vrf Default
    Verify that these new subnets are also not advertised in vrf Default
    Now, in the subnet share route map associated with vrf Default, add one rule to allow LANX.10 subnet and another
        rule to allow LANX.20 subnet
    Verify even now, these subnets are not advertised to remote peer in vrf Default
    Repeat the above steps for non-default vrf Red
    VXOA-56436	Testcase to verify prefix filtering for source protocol local/static in subnet share map with auto add local subnets disabled
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr]
        self.vrfs = [self.default_vrf, self.red_vrf]
        self.zones = ["Default", "Default"]

    def test_21_vrf_prefix_filtering_src_proto_local_static_tc02(self):
        #self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        #self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces

        for vrf in self.vrfs:
            # Create/update route map to associate with segment
            self.step.genStep("Create/update route map to associate with vrf %s" % vrf)
            self.add_redistribution_map(self.sp1, self.rtmaps[vrf], map_type="subshare-out", prio="10", src_proto="local", action="permit")

            # Enable SubnetSharing per vrf
            self.step.genStep("Enable SubnetSharing for vrf %s and disable auto advertise local lan subnets" % vrf)
            self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=vrf, rtmap_to_subsh=self.rtmaps[vrf], add_local_lan=False)

            # Create static route in vrf
            self.step.genStep("Create static route in vrfs %s" % vrf)
            self.create_static_route(self.sp1, subnet=self.static_route_prefix, vrf=vrf)
            time.sleep(30)

            # Verify connected lan subnet is not advertised to remote peer in vrf
            ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_vrf_lan_intfs[vrf])
            lan_subnet = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
            self.step.genStep("Verify connected lan subnet %s in vrf %s is not advertised to remote peer %s"
                              % (lan_subnet, vrf, self.sp2['name']))
            subnet_found = self.verify_subnet(self.sp2, subnet=lan_subnet, vrf=vrf)
            assert_false(subnet_found, "With auto advertise local lan subnets disabled in vrf %s, subnet %s is still found on remote peer %s"
                         % (vrf, lan_subnet, self.sp2['name']))

            # Verify static route is still advertised to remote peer in vrf
            self.step.genStep("Verify static route %s is still advertised in vrf %s to remote peer %s" % (self.static_route_prefix, vrf, self.sp2['name']))
            subnet_found = self.verify_subnet(self.sp2, subnet=self.static_route_prefix, vrf=vrf)
            assert_true(subnet_found, "Static route prefx %s is not found in vrf %s on remote peer %s"
                        % (self.static_route_prefix, vrf, self.sp2['name']))

            # Now, create LANX.10 and LANX.20 interfaces in vrf
            # TODO: Create sub-interfaces on lan1 for Default and on lan2 for Red vrf
            new_intf_subnets = [(lab_credentials.get('ip_1986') + '/24'), (lab_credentials.get('ip_1987') + '/24')]
            time.sleep(30)

            # Verify that these new subnets are also not advertised to remote peer
            self.step.genStep("Verify that these new subnets are also not advertised to remote peer")
            for subnet in new_intf_subnets:
                subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=vrf)
                assert_false(subnet_found, "With auto advertise local lan subnets disabled in vrf %s, newly added subnet %s is found on remote peer %s"
                             % (vrf, subnet, self.sp2['name']))

            # Now, in the subnet share route-map, add one rule to allow LANX.10 subnet and another rule to allow LANX.20 subnet
            self.step.genStep("Now, in the subnet share route-map, add one rule to allow LANX.10 subnet and another rule to allow LANX.20 subnet")
            self.add_redistribution_map(self.sp1, self.rtmaps[vrf], map_type="subshare-out", prio="20",
                                        src_proto="local", match_prefix=new_intf_subnets[0], action="allow")
            self.add_redistribution_map(self.sp1, self.rtmaps[vrf], map_type="subshare-out", prio="30",
                                        src_proto="local", match_prefix=new_intf_subnets[1], action="allow")
            time.sleep(30)

            # Verify even now that these newly added subnets are not advertised
            self.step.genStep("Verify even now that these newly added subnets are not advertised in vrf %s to remote peer %s" % (vrf, self.sp2['name']))
            for subnet in new_intf_subnets:
                subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=vrf)
                assert_false(subnet_found, "In vrf %s, auto advertise local lan subnets is disabled, but subnet %s is still found on remote peer %s"
                             % (vrf, subnet, self.sp2['name']))

    def tearDown(self):
        for vrf in self.vrfs:
            self.step.genStep("Delete static routes in vrf %s" % vrf)
            self.delete_static_routes(self.sp1, vrf=vrf)
        self.step.genStep("Remove redistribution map %s on appliance %s" % (self.rtmap_red, self.sp1['name']))
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_red)
