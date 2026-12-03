import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_09_vrf_advertised_metric_for_local_subnets
]
class Test09VrfAdvertisedMetricForLocalSubnets(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Configure metric for automatically added routes as 60 for vrf Default, and 50 for all Red vrf;
    Verify all "automatically added routes" in Default vrf are showing metric of 60, and auto added routes in
    vrf Red are showing 50. Now, change metric from 60 to 80 for vrf "Default"; verify remote peers are
    showing metric of 80 instead of 60.
    VXOA-56424	Testcase to verify advertised metric for local subnets
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """
    def init(self):
        self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr]
        self.vrfs = [self.default_vrf, self.red_vrf]
        self.zones = ["Default", "Default"]

    def test_09_vrf_advertised_metric_for_local_subnets(self):
        #self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        #self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces

        # Create/update route maps to associate with different segments
        metric_default = 60
        metric_red = 50
        self.step.genStep("Create/update route map %s to set metric %s for vrf %s" % (self.rtmap_default, metric_default, self.default_vrf))
        self.add_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out", prio="10", src_proto="local", action="permit", set_metric=metric_default)
        self.step.genStep("Create/update route map %s to set metric %s for vrf %s" % (self.rtmap_red, metric_red, self.red_vrf))
        self.add_redistribution_map(self.sp1, self.rtmap_red, map_type="subshare-out", prio="10", src_proto="local", action="permit", set_metric=metric_red)

        # Enable SubnetSharing per vrf
        self.step.genStep("Enable subnet sharing for vrfs Default and Red and associate them with subnet share maps")
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.default_vrf, rtmap_to_subsh=self.rtmap_default)
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.red_vrf, rtmap_to_subsh=self.rtmap_red)

        # Create static route in vrfs Default & Red
        self.step.genStep("Create static route in vrfs %s & %s" % (self.default_vrf, self.red_vrf))
        for vrf in self.vrfs:
            self.create_static_route(self.sp1, subnet=self.static_route_prefix, vrf=vrf)
        time.sleep(30)

        # Verify routes in vrfs Default and Red on remote peer
        self.step.genStep("Verify routes in vrf %s on remote peer %s" % (self.default_vrf, self.sp2['name']))
        ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_intf_to_default_vrf_vr)
        lan_subnet = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
        subnet_list_default = [self.static_route_prefix, lan_subnet] + self.sp1_wan_subnets
        for subnet in subnet_list_default:
            subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.default_vrf, metric=metric_default)
            assert_true(subnet_found, "Subnet %s with metric %s is not found on remote peer %s in vrf %s" % (subnet, metric_default, self.sp2['name'], self.default_vrf))

        self.step.genStep("Verify routes in vrf %s on remote peer %s" % (self.red_vrf, self.sp2['name']))
        ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_intf_to_red_vrf_vr)
        lan_subnet = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
        subnet_list_red = [self.static_route_prefix, lan_subnet]
        for subnet in subnet_list_red:
            subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.vrfs[1], metric=metric_red)
            assert_true(subnet_found, "Subnet %s with metric %s is not found on remote peer %s in vrf %s" % (subnet, metric_red, self.sp2['name'], self.vrfs[1]))

        # Change metric for local/static routes advertised in vrf Default
        metric_default = 80
        self.step.genStep("Change metric to %s for local/static routes advertised in vrf %s" % (metric_default, self.default_vrf))
        self.add_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out", prio="10", src_proto="local", action="permit", set_metric=metric_default)
        time.sleep(30)
        for subnet in subnet_list_default:
            subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.default_vrf, metric=metric_default)
            assert_true(subnet_found, "Subnet %s with metric %s is not found on remote peer %s in vrf %s" % (subnet, metric_default, self.sp2['name'], self.default_vrf))

    def tearDown(self):
        for vrf in self.vrfs:
            self.step.genStep("Delete static route in vrf %s" % vrf)
            self.delete_static_routes(self.sp1, vrf=vrf)
        self.step.genStep("Remove redistribution map")
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_red)
