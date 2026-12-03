import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_ipsla,
    pytest.mark.test_aa_00_IPSLA_VRF_SetUp
]
class test_aa_00_IPSLA_VRF_SetUp(SystemVxoaVRFTemp, TestCase):
    """
    VXOA:Setup for vrf Preconfiguration.
    1. Create segments , enables subnets sharing
    2. Update deployment page ,Set lan0 ,lan1 and lan2 interface of appliance ECVA and ECVB as Default
    3. Create BIO
    author: Natasha
    """
    def init(self):
        self.vrf_init()
        self.interface = [[self.drive_data["apply_vrf_interface"][1]],[self.drive_data["apply_vrf_interface"][0]]]

        self.redistmaps = self.drive_data['redistmaps']
        self.default_vrf = "Default"
        self.red_vrf = self.drive_data['all_segments'][1]

        self.rtmaps = {}
        self.rtmaps = {self.default_vrf: self.redistmaps[0], self.red_vrf: self.redistmaps[1]}
        self.rtmap_default = self.rtmaps[self.default_vrf]
        self.rtmap_red = self.rtmaps[self.red_vrf]
        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('c')
        ]



    def test_aa_00_IPSLA_VRF_SetUp(self):
        self.init()
        self.add_segments()
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interface[1], vrfs=["Default"], zones=["Default"])


        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interface[1], vrfs=["Default"], zones=["Default"])

        self.step.genStep("Create/update redistribution map to associate with Default and Red vrf. Allow any source protocol including ospf and bgp.")
        for sp in self.sps:
            for rtmap in [self.rtmap_default, self.rtmap_red]:
                self.add_redistribution_map(sp, rtmap, map_type="subshare-out", prio="10", src_proto='any', action='permit')

        self.step.genStep("Enable SubnetSharing for vrf %s and %s" % (self.default_vrf, self.red_vrf))
        for vrf, rtmap in zip([self.default_vrf, self.red_vrf], [self.rtmap_default, self.rtmap_red]):
            self.enable_subnet_sharing_per_vrf(sps=self.sps, vrf=vrf, rtmap_to_subsh=rtmap)

        self.createBIO_vrf()


