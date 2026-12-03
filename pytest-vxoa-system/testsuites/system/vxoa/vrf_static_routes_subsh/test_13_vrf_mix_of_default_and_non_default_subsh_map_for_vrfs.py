import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_13_vrf_mix_of_default_and_non_default_subsh_map_for_vrfs
]
class Test13VrfMixOfDefaultAndNonDefaultSubshMapForVrfs(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Configure three VRFs (Default, Red, Blue); Use default sub-share map for "Default" & "Red" vrfs, and
    create new map for "Blue"; Allow local, bgp, ospf in default route-map and allow only local in the
    other route-map; Verify functionality.
    VXOA-56428	Testcase to verify mix of default and non-default subnet share map for different vrfs
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """
    def init(self):
        self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr, self.sp1_intf_to_blue_vrf_vr]
        self.vrfs = [self.default_vrf, self.red_vrf, self.blue_vrf]
        self.zones = ["Default", "Default", "Default"]


    def test_13_vrf_mix_of_default_and_non_default_subsh_map_for_vrfs(self):
        #self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        #self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces

        # Create static route in vrfs Default & Red
        self.step.genStep("Create static route in vrfs %s, %s & %s" % (self.vrfs[0], self.vrfs[1], self.vrfs[2]))
        static_route_prefix = self.drive_data['static_route_prefix'][0]
        static_route_prefix = str(static_route_prefix)
        route_params = {self.vrfs[0]: {'nhop': self.tb_params['VR5-G1'], 'interface': 'lan1'},
                        self.vrfs[1]: {'nhop': self.tb_params['VR6-G1'], 'interface': 'lan2'},
                        self.vrfs[2]: {'nhop': self.tb_params['VR8-G1'], 'interface': 'lan3'}}
        for vrf in self.vrfs:
            self.create_static_route(self.sp1, subnet=static_route_prefix, vrf=vrf,
                                     nhop=route_params[vrf]['nhop'], interface=route_params[vrf]['interface'])

        # Create route maps to associate with different segments
        self.step.genStep("Create route-maps to associate with different segments")
        self.add_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out", prio=10, src_proto='local',
                                    action='permit')
        self.add_redistribution_map(self.sp1, self.rtmap_blue, map_type="subshare-out", prio=10, src_proto='local',
                                    action='permit')

        # Enable SubnetSharing per vrf and use respective rtmap for each vrf
        self.step.genStep("Associate rtmap %s to vrfs %s and %s, and rtmap %s to vrf %s"
                          % (self.rtmap_default, self.default_vrf, self.red_vrf, self.rtmap_blue, self.blue_vrf))
        self.rtmaps[self.red_vrf] = self.rtmap_default
        for i in range(3):
            vrf = self.vrfs[i]
            self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=vrf, rtmap_to_subsh=self.rtmaps[vrf])

        time.sleep(30)
        # Verify routes in different vrfs on remote peer
        for vrf in self.vrfs:
            self.step.genStep("Verify presence of advertised static route in vrf %s on appliance %s" % (vrf, self.sp2['name']))
            subnet_found = self.verify_subnet(self.sp2, subnet=static_route_prefix, vrf=vrf)
            assert_true(subnet_found, "With subnet sharing enabled for static routes in vrf %s, static route not found in remote peer" % vrf)

        self.step.genStep("Update route-maps on %s to deny static route advertisement" % self.sp1['name'])
        self.add_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out", prio=10, src_proto='local',
                                    action='deny')
        self.add_redistribution_map(self.sp1, self.rtmap_blue, map_type="subshare-out", prio=10, src_proto='local',
                                    action='deny')
        time.sleep(30)

        # Verify routes in different vrfs on remote peer
        for vrf in self.vrfs:
            self.step.genStep("Verify static route is not present in vrf %s on appliance %s" % (vrf, self.sp2['name']))
            subnet_found = self.verify_subnet(self.sp2, subnet=static_route_prefix, vrf=vrf)
            assert_false(subnet_found, "With subnet sharing disabled for static routes in vrf %s, static route found in remote peer" % vrf)

    def tearDown(self):
        for vrf in self.vrfs:
            self.step.genStep("Delete static routes in vrf %s" % vrf)
            self.delete_static_routes(self.sp1, vrf=vrf)
        self.step.genStep("Remove redistribution map %s" % self.rtmap_blue)
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_blue)
