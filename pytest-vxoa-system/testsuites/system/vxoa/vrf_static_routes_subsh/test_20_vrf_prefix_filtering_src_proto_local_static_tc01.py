import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_20_vrf_prefix_filtering_src_proto_local_static_tc01
]
class Test20VrfPrefixFilteringSrcProtoLocalStaticTC01(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Enable "Automatically advertise local LAN subnets" in vrf Default
    Create a static route for say prefix A in vrf Default
    Subnet share route map is set to allow for source protocol "Local/Static" in vrf Default
    Verify LAN subnet and static route prefix A are advertised to remote peer in vrf Default
    Now, create LANX.10 and LANX.20 interfaces in vrf Default
    Verify that these newly added subnets are also advertised to remote peer in vrf Default
    Now, in the subnet share route-map associated with vrf Default, add one rule to deny LANX.10 subnet and another rule
      to deny LANX.20 subnet
    Now, verify that these newly added subnets are not advertised to remote peer in vrf Default.
    Repeat the above steps non-default vrf Red
    VXOA-56435	Testcase to verify prefix filtering for source protocol local/static in subnet share map with auto add local subnets enabled
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr]
        self.vrfs = [self.default_vrf, self.red_vrf]
        self.zones = ["Default", "Default"]

    def test_20_vrf_prefix_filtering_src_proto_local_static_tc01(self):
        #self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        #self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces

        # temp changes
        #self.rtmaps[self.red_vrf] = "Reddd_rtmap_to_subsh"
        #self.rtmap_red = self.rtmaps[self.red_vrf]
        for vrf in self.vrfs:
            # Create/update route map to associate with segment
            self.step.genStep("Create/update route map to associate with vrf %s" %vrf)
            self.add_redistribution_map(self.sp1, self.rtmaps[vrf], map_type="subshare-out", prio="10", src_proto="local", action="permit")

            # Enable SubnetSharing per vrf
            self.step.genStep("Enable SubnetSharing for vrf %s and enable auto advertise local lan subnets" % vrf)
            self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=vrf, rtmap_to_subsh=self.rtmaps[vrf], add_local_lan=True)

            # Create static route in vrf
            self.step.genStep("Create static route in vrf %s" % vrf)
            self.create_static_route(self.sp1, subnet=self.static_route_prefix, vrf=vrf)
            time.sleep(30)

            # Verify connected lan subnets and static route are advertised to remote peer in respective vrf
            ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_vrf_lan_intfs[vrf])
            lan_subnet = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
            subnet_list = [self.static_route_prefix, lan_subnet]
            self.step.genStep("Verify connected lan subnet and static route in vrf %s are advertised to remote peer %s"
                              % (vrf, self.sp2['name']))
            for subnet in subnet_list:
                for i in range(5):
                    subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=vrf)
                    if subnet_found:
                        break
                    time.sleep(10)
                assert_true(subnet_found, "With subnet sharing for local/static routes enabled in vrf %s, subnet %s is "
                                          "still not found on remote peer %s" % (vrf, subnet, self.sp2['name']))

            # Now, create LANX.10 and LANX.20 interfaces in vrf
            self.step.genStep("Create sub-interfaces in vrf %s" %vrf)
            # TODO: Create sub-interfaces on lan1 for Default and on lan2 for Red vrf
            #new_intf_subnets = ['<redacted-ip>/24', '10.28.132.0.24']
            new_intf_subnets = []

            time.sleep(30)
            # Verify that these new subnets are also advertised to remote peer
            self.step.genStep("Verify that these new subnets are also advertised to remote peer")
            for subnet in new_intf_subnets:
                for i in range(5):
                    subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=vrf)
                    if subnet_found:
                        break
                    time.sleep(10)
                assert_true(subnet_found, "With subnet sharing for local/static routes enabled in vrf %s, newly added "
                                          "subnet %s is not found on remote peer %s" % (vrf, subnet, self.sp2['name']))

            # Remove below line and uncomment one above after sub-intf creation
            new_intf_subnets = [(lab_credentials.get('ip_1907') + '/24'), (lab_credentials.get('ip_1910') + '/24')]
            # Now, in the subnet share route-map, add one rule to deny LANX.10 subnet and another rule to deny LANX.20 subnet
            self.step.genStep("Now, in the subnet share route-map, add one rule to deny LANX.10 subnet and another rule to deny LANX.20 subnet")
            self.add_redistribution_map(self.sp1, self.rtmaps[vrf], map_type="subshare-out", prio="20",
                                        src_proto="local", match_prefix=new_intf_subnets[0], action="deny")
            self.add_redistribution_map(self.sp1, self.rtmaps[vrf], map_type="subshare-out", prio="30",
                                        src_proto="local", match_prefix=new_intf_subnets[1], action="deny")
            time.sleep(30)
            # Now, verify that these newly added subnets are not advertised
            self.step.genStep("Now, verify that these new added subnets are not advertised")
            for subnet in new_intf_subnets:
                for i in range(5):
                    subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=vrf)
                    if not subnet_found:
                        break
                    time.sleep(10)
                assert_false(subnet_found, "In vrf %s, subnet %s advertisement is denied through prefix filtering in "
                                           "subshare map, but is still found on remote peer %s" % (vrf, subnet, self.sp2['name']))

    def tearDown(self):
        for vrf in self.vrfs:
            self.step.genStep("Delete static route in vrf %s" % vrf)
            self.delete_static_routes(self.sp1, vrf=vrf)
        self.step.genStep("Remove redistribution map %s on appliance %s" % (self.rtmap_red, self.sp1['name']))
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_red)
