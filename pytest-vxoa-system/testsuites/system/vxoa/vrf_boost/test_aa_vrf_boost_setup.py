import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_boost,
    pytest.mark.vrf_overlays_boosts_common,
    pytest.mark.vrf_overlays_boosts_and_no_boost_mini,
    pytest.mark.vrf_overlays_boosts_mini,
    pytest.mark.t
]
class TestAaVrfBoostSetup(SystemVxoaVrfBoostPerOverlayTemp, TestCase):
    """
    Setup base config for boost with vrf testcases.
    VXOA-62369: Testcase to setup base config for boost with vrf feature test
    author: lab_user
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def init(self):
        pass

    def test_aa_vrf_boost_setup(self):
        # Configure boost on appliances
        self.configureBoostLicenseUnderDeployment(boost=10000)
        self.vrf_init()
        self.add_segments()  # Enable segmentation, delete existing segments, and add new segments
        # self.set_label()
        # Update deployment profile
        for sp in self.sps:
            self.update_deployment_profile_vrf(sp, interfaces=self.interfaces[sp['name']], label_update=True,
                                               labels=self.labels[sp['name']], vrfs=self.vrfs[sp['name']], zone_update=True, zones=self.dep_zones,
                                               fwmode_update=True, fwmodes=self.dep_fwmodes)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        # Create/update route maps to associate with different segments
        self.step.genStep("Create/update route maps to associate with different segments")
        for sp in self.sps:
            for i in range(2):
                self.add_redistribution_map(sp, self.redistmaps[i], map_type="subshare-out", prio="10",
                                            src_proto="local", action="permit")

        # Enable SubnetSharing per vrf
        self.step.genStep("Enable SubnetSharing per vrf")
        self.enable_subnet_sharing_per_vrf(sps=self.sps, vrf=self.segments[0], rtmap_to_subsh=self.rtmap_default)
        self.enable_subnet_sharing_per_vrf(sps=self.sps, vrf=self.segments[1], rtmap_to_subsh=self.rtmap_red)

        # Create static routes
        self.step.genStep("Create static routes on %s & %s" % (self.sps[0]['name'], self.sps[1]['name']))
        prefix = self.tb_params['tga2-eth1']
        prefix = prefix + "/32"
        self.create_static_route(self.sps[0], subnet=prefix, vrf=self.segments[0],
                                     nhop=self.tb_params['VR1-G1'], interface='lan1')
        prefix = self.tb_params['tgb2-eth1']
        prefix = prefix + "/32"
        self.create_static_route(self.sps[1], subnet=prefix, vrf=self.segments[0],
                                 nhop=self.tb_params['VR5-G1'], interface='lan1')

        self.vrs = createSpecificVRInfo(["VR1", "VR5"])
        cmd_list = ['conf t',
                     'ip route %s 255.255.255.255 %s' % (self.tb_params['tgb2-eth1'], self.tb_params['ecva-lan1']),
                     'exit']
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        cmd_list = ['conf t',
                     'ip route %s 255.255.255.255 %s' % (self.tb_params['tga2-eth1'], self.tb_params['ecvb-lan1']),
                     'exit']
        self.config_vr(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
