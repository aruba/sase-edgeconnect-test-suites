import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_23_vrf_local_metric_for_auto_added_subnets
]
class Test23VrfLocalMetricForAutoAddedSubnets(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Configure local metric (one on the main routes page) and verify the functionality.
    Verify that only local connected subnets are impacted by this configuration. Static routes will use default metric of 50.
    First test with vrf Default and then repeat the steps with vrf Red.
    VXOA-56438	Testcase to verify local metric for auto added subnets
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr]
        self.vrfs = [self.default_vrf, self.red_vrf]
        self.zones = ["Default", "Default"]

    def test_23_vrf_local_metric_for_auto_added_subnets(self):
        #self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        #self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces

        for vrf in self.vrfs:
            local_metric = 75  # Local metric to be set
            subsh_map_def_metric = 50  # Default value of metric for subnet share map
            self.step.genStep("Create/update route map %s for vrf %s" % (self.rtmaps[vrf], vrf))
            self.add_redistribution_map(self.sp1, self.rtmaps[vrf], map_type="subshare-out", prio="10", src_proto="local", action="permit")

            # Enable SubnetSharing per vrf
            self.step.genStep("Enable subnet sharing for vrf %s and associate subnet share map %s" % (vrf, self.rtmaps[vrf]))
            self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=vrf, rtmap_to_subsh=self.rtmaps[vrf], add_local_metric=local_metric)

            # Create static route in vrf
            self.step.genStep("Create static route in vrf %s" % vrf)
            self.create_static_route(self.sp1, subnet=self.static_route_prefix, vrf=vrf)

            self.step.genStep("Wait for 30 seconds for routes to get subnet shared to remote peer")
            time.sleep(30)

            # Verify advertised local subnets are showing expected metric on remote peer
            self.step.genStep("Verify advertised local subnets in vrf %s on remote peer %s show metric of %s"
                              % (vrf, self.sp2['name'], local_metric))
            ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_vrf_lan_intfs[vrf])
            lan_subnet = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
            if vrf == "Default":
                subnet_list = [lan_subnet] + self.sp1_wan_subnets
            else:
                subnet_list = [lan_subnet]
            for subnet in subnet_list:
                subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=vrf, metric=local_metric)
                assert_true(subnet_found, "Subnet %s with metric %s is not found on remote peer %s in vrf %s"
                            % (subnet, local_metric, self.sp2['name'], vrf))

            # Verify advertised static routes are showing expected metric on remote peer
            self.step.genStep("Verify advertised static route in vrf %s on remote peer %s show metric of %s"
                              % (vrf, self.sp2['name'], subsh_map_def_metric))
            subnet_found = self.verify_subnet(self.sp2, subnet=self.static_route_prefix, vrf=vrf, metric=subsh_map_def_metric)
            assert_true(subnet_found, "Subnet %s with metric %s is not found on remote peer %s in vrf %s"
                            % (subnet, subsh_map_def_metric, self.sp2['name'], vrf))

    def tearDown(self):
        for vrf in self.vrfs:
            self.step.genStep("Delete static route in vrf %s" % vrf)
            self.delete_static_routes(self.sp1, vrf=vrf)
        self.step.genStep("Remove redistribution map")
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_red)

