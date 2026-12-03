import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_25_vrf_local_metric_override_inside_subsh_map_plus_prefix_filtering
]
class Test25VrfLocalMetricOverrideInsideSubshMapiPlusPrefixFiltering(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Configure local metric (one on the main routes page) and add rule inside subnet share map with source protocol "local"
    to match lan subnet prefix and set metric to different value say override_metric1. Add another rule to match rest all
    subnets (no filtering) and set metric to another value say override_metric2.
    First test with vrf Default and then repeat the steps with vrf Red.
    Verify that all advertised subnets show following expected values:
    Default vrf:- local lan subnet: override_metric1; static: override_metric2 & local wan: override_metric2
    Red vrf:-  local lan subnet: override_metric1; static: override_metric2
    VXOA-56440	Testcase to verify overriding local metric and prefix filtering inside subnet share map
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr]
        self.vrfs = [self.default_vrf, self.red_vrf]
        self.zones = ["Default", "Default"]

    def test_25_vrf_local_metric_override_inside_subsh_map_plus_prefix_filtering(self):
        #self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        #self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces

        for vrf in self.vrfs:
            local_metric = 75  # Local metric to be set
            subsh_map_def_metric = 50  # Default value of metric for subnet share map
            override_metric = 80

            ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_vrf_lan_intfs[vrf])
            lan_subnet = self.derive_nw_from_ip_mask(ip=ip, mask=mask)

            self.step.genStep("Create/update route map %s for vrf %s" % (self.rtmaps[vrf], vrf))
            self.add_redistribution_map(self.sp1, self.rtmaps[vrf], map_type="subshare-out", prio="10", src_proto="local",
                                        match_prefix=lan_subnet, action="permit", set_metric=override_metric)
            self.add_redistribution_map(self.sp1, self.rtmaps[vrf], map_type="subshare-out", prio="20", src_proto="local",
                                        action="permit")

            # Enable SubnetSharing per vrf
            self.step.genStep("Enable subnet sharing for vrf %s and associate subnet share map %s" % (vrf, self.rtmaps[vrf]))
            self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=vrf, rtmap_to_subsh=self.rtmaps[vrf], add_local_metric=local_metric)

            # Create static route in vrf
            self.step.genStep("Create static route in vrf %s" % vrf)
            self.create_static_route(self.sp1, subnet=self.static_route_prefix, vrf=vrf)

            self.step.genStep("Wait for 30 seconds for routes to get subnet shared with peer %s" % self.sp2['name'])
            time.sleep(30)

            # Verify advertised subnets are showing expected metric on remote peer
            self.step.genStep("Verify lan subnet %s shows metric of %s on remote peer %s in vrf %s"
                              % (lan_subnet, override_metric, self.sp2['name'], vrf))
            subnet_found = self.verify_subnet(self.sp2, subnet=lan_subnet, vrf=vrf, metric=override_metric)
            assert_true(subnet_found, "Subnet %s with metric %s is not found on remote peer %s in vrf %s"
                        % (lan_subnet, override_metric, self.sp2['name'], vrf))
            if vrf == "Default":
                types = "loopback0 and wan"
                subnet_list = [self.sp1_lo0_ip + "/" + self.sp1_lo0_mask] + self.sp1_wan_subnets
            else:
                types = "loopback1"
                subnet_list = [self.sp1_lo1_ip + "/" + self.sp1_lo1_mask]
            self.step.genStep("Verify other local advertised subnets (%s) in vrf %s on remote peer %s show metric of %s"
                              % (types, vrf, self.sp2['name'], local_metric))
            for subnet in subnet_list:
                subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=vrf, metric=local_metric)
                assert_true(subnet_found, "Subnet %s with metric %s is not found on remote peer %s in vrf %s"
                            % (subnet, local_metric, self.sp2['name'], vrf))

            self.step.genStep("Verify static route in vrf %s on remote peer %s show metric of %s"
                              % (vrf, self.sp2['name'], subsh_map_def_metric))
            subnet_found = self.verify_subnet(self.sp2, subnet=self.static_route_prefix, vrf=vrf, metric=subsh_map_def_metric)
            assert_true(subnet_found, "Subnet %s with metric %s is not found on remote peer %s in vrf %s"
                            % (self.static_route_prefix, subsh_map_def_metric, self.sp2['name'], vrf))

    def tearDown(self):
        for vrf in self.vrfs:
            self.step.genStep("Delete static route in vrf %s" % vrf)
            self.delete_static_routes(self.sp1, vrf=vrf)
        self.step.genStep("Remove redistribution map")
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_red)
