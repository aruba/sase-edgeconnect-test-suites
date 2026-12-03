import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_26_vrf_cfd_60649
]
class test26VrfCfd60649(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    VXOA-62255:         TE-860 Automation of cfd VXOA-60649 , route redistribution issue -static routes not getting
                        advertised
    author:             Pavan JH

    Category/group:     systemtest_vrf_static_route_subsh,test_26_vrf_cfd_60649
    Feature:            Route redistribution,Static Route
    CFD:                VXOA-60649 and TE-863
    Keywords:           VRF Support for Static Routes and Subnet Sharing
    Supported version:  NA

    Issue:
    ======
    when routemap is configured to deny multiple prefix list is same rule and allow the same prefix with different
    subnet mask in another rule, route redistribution is not working properly

    Steps
    ===========
    1)Configure tunnels between two appliances ecva and ecvb
    2)Configure static route <redacted-ip>/8, <redacted-ip>/9, <redacted-ip>/12 on appliance ecva on both default and Red Segment
    3)Check the static routes are advertised on ecvb appliance in routes page for both default and Red Segment
    4)Now configure rtmap with rule 5 to deny <redacted-ip>/9|<redacted-ip>/12 on both default and Red Segment
    5)Also configure rtmap with rule 6 to allow <redacted-ip>/8 and apply it on both default and Red Segment
    6)Check the route <redacted-ip>/8 is learnt on appliance evcb on both default and Red Segment
    7) at step 6, <redacted-ip>/8 should be learnt on appliance ecvb on both default and Red Segment

    """
    def init(self):
        self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr]
        self.vrfs = [self.default_vrf, self.red_vrf]

        #variables fetched from drive data for TC #26 :CFD 60649
        self.static_prefix_rule5 = self.drive_data['static_prefix_rule5']

    def test_26_vrf_cfd_60649(self):

        self.step.genInfo("==========================================================================================")
        self.step.genStep(" Create route maps in default & red segment on %s " % (self.sp2['name']))
        self.step.genInfo("==========================================================================================")
        self.add_redistribution_map(self.sp2, self.rtmap_default, map_type="subshare-out", prio="10",
                                    src_proto="local", action="permit")
        self.add_redistribution_map(self.sp2, self.rtmap_red, map_type="subshare-out", prio="10",
                                    src_proto="local",action="permit")


        # Enable SubnetSharing per vrf
        self.step.genInfo("==========================================================================================")
        self.step.genStep(" Enable SubnetSharing for default & red segment on %s " % (self.sp2['name']))
        self.step.genInfo("==========================================================================================")

        self.enable_subnet_sharing_per_vrf(sps=[self.sp2], vrf=self.vrfs[0], rtmap_to_subsh=self.rtmap_default)
        self.enable_subnet_sharing_per_vrf(sps=[self.sp2], vrf=self.vrfs[1], rtmap_to_subsh=self.rtmap_red)

        # Create static route in vrfs Default
        self.step.genInfo("==========================================================================================")
        self.step.genStep("Create static route in vrfs default & red")
        self.step.genInfo("==========================================================================================")

        for i in range(len(self.static_prefix_rule5)):
            static_route_prefix = self.static_prefix_rule5[i]
            static_route_prefix = str(static_route_prefix)
            for j in range(2):
                self.create_static_route(self.sp2, subnet=static_route_prefix, vrf=self.vrfs[j])
        self.step.genInfo("Wait for 60 seconds")
        time.sleep(60)

        self.step.genInfo("==========================================================================================")
        self.step.genStep("Verify  ALL routes on remote peer %s " % (self.sp1['name']))
        self.step.genInfo("==========================================================================================")

        for i in range(len(self.static_prefix_rule5)):
            for k in range(2):
                self.step.genStep("Verify presence of advertised static route = %s in vrf = %s on appliance = %s"
                                  % (self.static_prefix_rule5[i],self.vrfs[k],self.sp1['name']))
                subnet_found = self.verify_subnet(self.sp1, subnet=self.static_prefix_rule5[i], vrf=self.vrfs[k])
                assert_true(subnet_found, "subnet "+self.static_prefix_rule5[i]+" was NOT found on vrf = "+self.vrfs[k]+": NOT EXPECTED RESULT !! Alert !!")
                self.step.genStep("################ Static route prefix = %s is subnet  shared in vrf = %s to remote peer =%s ####"
                                  "############ " % (self.static_prefix_rule5[i], self.vrfs[k], self.sp1['name']))

        self.step.genInfo("==========================================================================================")
        self.step.genStep("Update default route map with Rule 5:deny %s & %s Rule6: allow %s on both default and red "
                          "segment " % (
                            self.static_prefix_rule5[1], self.static_prefix_rule5[2], self.static_prefix_rule5[0]))
        self.step.genInfo("==========================================================================================")
        self.add_redistribution_map(self.sp2, self.rtmap_default, map_type="subshare-out", prio="5",
                                    src_proto="local", action="deny",
                                    match_prefix=self.static_prefix_rule5[1]+"|"+self.static_prefix_rule5[2])
        self.add_redistribution_map(self.sp2, self.rtmap_default, map_type="subshare-out", prio="6",
                                    src_proto="local", action="permit", match_prefix=self.static_prefix_rule5[0])
        self.add_redistribution_map(self.sp2, self.rtmap_red, map_type="subshare-out", prio="5",
                                    src_proto="local", action="deny",
                                    match_prefix=self.static_prefix_rule5[1]+"|"+self.static_prefix_rule5[2])
        self.add_redistribution_map(self.sp2, self.rtmap_red, map_type="subshare-out", prio="6",
                                    src_proto="local", action="permit", match_prefix=self.static_prefix_rule5[0])

        self.step.genInfo("Wait for 60 seconds")
        time.sleep(60)

        self.step.genInfo("==========================================================================================")
        self.step.genStep("Verify routes on remote peer %s for default & Red segment" % (self.sp1['name']))
        self.step.genInfo("==========================================================================================")

        for i in range(len(self.static_prefix_rule5)):
            for idx in range(2):
                if i == 0:
                    self.step.genStep(
                        "Verify presence of advertised static route = %s  in vrf = %s on appliance = %s" % (
                            self.static_prefix_rule5[i],self.vrfs[idx],self.sp1['name']))
                    subnet_found = self.verify_subnet(self.sp1, subnet=self.static_prefix_rule5[i], vrf=self.vrfs[idx])
                    assert_true(subnet_found, "subnet "+self.static_prefix_rule5[i]+" was NOT found on vrf = "+self.vrfs[idx]+": NOT EXPECTED RESULT !! Alert !!")
                    self.step.genStep("################ Static route prefix = %s is subnet shared in vrf = %s to "
                                      "remote peer = %s ################ " % ( self.static_prefix_rule5[i], self.vrfs[idx], self.sp1['name']))
                else:
                    self.step.genStep(
                        "Verify static route subnet = %s is not present in vrf = %s on appliance = %s" % (
                            self.static_prefix_rule5[i],self.vrfs[idx], self.sp1['name']))
                    subnet_found = self.verify_subnet(self.sp1, subnet=self.static_prefix_rule5[i], vrf=self.vrfs[idx])
                    assert_false(subnet_found, "subnet "+self.static_prefix_rule5[i]+" was found on vrf = "+self.vrfs[idx]+": NOT EXPECTED RESULT !! Alert !!")
                    self.step.genStep(" ################ With subnet sharing enabled for static routes in default & "
                                      "red vrf and deny rule in rtmap,static route = %s not found in   "
                                      "vrf = %s  on remote peer = %s ################"
                                      % (self.static_prefix_rule5[i], self.vrfs[idx], self.sp1['name']))

    def tearDown(self):
        self.step.genStep("Delete static routes")
        for i in range(2):
            self.delete_static_routes(self.sp2,self.vrfs[i])
        self.step.genStep("Remove/reset redistribution maps")
        self.remove_redistribution_map(self.sp2, rtmap=self.rtmap_default, map_type="subshare-out")
        self.remove_redistribution_map(self.sp2, rtmap=self.rtmap_red, map_type="subshare-out")