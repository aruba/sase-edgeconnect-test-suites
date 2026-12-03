import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_3rdpartyipsec_mini_regression,
    pytest.mark.test_vrf_3rdpartyipsec_aa_setup
]
class TestVRF3rdPartyIpsecSetup(SystemVxoa3rdPartyIPSecTemp, SystemVxoaVRFTemp, TestCase):
    """
    Setup for 3rd Party IPSec Test Cases.

    author: yizhang
    """
    def init(self):
        self.zs = zscalerTools()
        self.zs.login()
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.gms_rest.pushLabels()

    def test_vrf_3rdpartyipsec_aa_setup(self):

        self.setInternalSubnets(self.internal_subnets)
        self.setService(self.service)

        self.applyOverlay()

        self.disableEnforceOverlay()

        self.addLabels()

        self.configVRRP()

        self.vrf_init()
        self.vrfs_sp1 = [self.all_segments[0], 'Default']
        self.src_segment = self.all_segments[0]
        self.dst_segment = 'Default'
        self.zones = self.drive_data["all_zones"]
        self.interfaces = self.drive_data["appA_lan_interfaces"]
        self.add_segments(self.all_segments)
        segments = self.get_segments()
        self.step.genInfo("Available segments: %s" % segments)
        assert_true(all(seg in [seg_details['name'] for seg_details in segments] for seg in self.all_segments), "Unable to find added segment")
        self.sps = ApMgmGlobals.getallAppliance()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs_sp1, zones=self.zones)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.src_segment, dst_segment=self.dst_segment, action="allow")

    def tearDown(self):
        self.zs.activateConfigurationChanges()
        self.zs.logout()
