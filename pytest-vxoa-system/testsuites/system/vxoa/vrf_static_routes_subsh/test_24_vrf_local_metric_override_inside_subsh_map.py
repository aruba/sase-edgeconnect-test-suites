import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_24_vrf_local_metric_override_inside_subsh_map
]
class Test24VrfLocalMetricOverrideInsideSubshMap(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Configure local metric (one on the main routes page) and set/override metric inside subnet share map for source
    protocol "Local/Static". Verify that all advertised subnets, local lan and static & local wan also for vrf Default,
    show metric of override value set in subshare map.
    First test with vrf Default and then repeat the steps with vrf Red.
    VXOA-56439	Testcase to verify overriding local metric inside subnet share map
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr]
        self.vrfs = [self.default_vrf, self.red_vrf]
        self.zones = ["Default", "Default"]

    def test_24_vrf_local_metric_override_inside_subsh_map(self):
        #self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        #self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces

        for vrf in self.vrfs:
            local_metric = 75  # Local metric to be set
            subsh_map_def_metric = 50  # Default value of metric for subnet share map
            override_metric = 80
            self.step.genStep("Create/update route map %s for vrf %s" % (self.rtmaps[vrf], vrf))
            self.add_redistribution_map(self.sp1, self.rtmaps[vrf], map_type="subshare-out", prio="10", src_proto="local",
                                        action="permit", set_metric=override_metric)

            # Enable SubnetSharing per vrf
            self.step.genStep("Enable subnet sharing for vrf %s and associate subnet share map %s" % (vrf, self.rtmaps[vrf]))
            self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=vrf, rtmap_to_subsh=self.rtmaps[vrf], add_local_metric=local_metric)

            # Create static route in vrf
            self.step.genStep("Create static route in vrf %s" % vrf)
            self.create_static_route(self.sp1, subnet=self.static_route_prefix, vrf=vrf)

            self.step.genStep("Wait for 30 seconds for routes to get subnet shared with peer %s" % self.sp2['name'])
            time.sleep(30)

            # Verify advertised local subnets are showing expected metric on remote peer
            if vrf == "Default":
                types = "lan, wan and static"
            else:
                types = "lan and static"
            self.step.genStep("Verify advertised subnets (%s) in vrf %s on remote peer %s show metric of %s"
                              % (types, vrf, self.sp2['name'], override_metric))
            ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_vrf_lan_intfs[vrf])
            lan_subnet = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
            if vrf == "Default":
                subnet_list = [lan_subnet] + self.sp1_wan_subnets
            else:
                subnet_list = [lan_subnet]
            subnet_list += [self.static_route_prefix]
            for subnet in subnet_list:
                for i in range(5):
                    subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=vrf, metric=override_metric)
                    if subnet_found:
                        break
                    time.sleep(10)
                assert_true(subnet_found, "Subnet %s with metric %s is not found on remote peer %s in vrf %s"
                            % (subnet, override_metric, self.sp2['name'], vrf))

    def tearDown(self):
        for vrf in self.vrfs:
            self.step.genStep("Delete static route in vrf %s" % vrf)
            self.delete_static_routes(self.sp1, vrf=vrf)
        self.step.genStep("Remove redistribution map")
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_red)
