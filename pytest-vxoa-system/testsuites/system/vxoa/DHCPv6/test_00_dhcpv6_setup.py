import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_dhcpv6_temp import SystemVxoaDHCPv6Temp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_dhcpv6,
    pytest.mark.test_00_dhcpv6_setup
]
class Test01DHCPv6Appliance(SystemVxoaDHCPv6Temp,TestCase):
    """
    VXOA-VXOA-62284:TE-890/VXOA-50133 setup
    Description: verfiying the DHCPv6 address recived from the VR1 acting as the DHCPv6 server.
    Supported Version: <redacted-ip>,<redacted-ip>+
    author: Jkumar

    steps:
        1. Remove the default Overaly Association then delete overlay.
        2. Disable the segmentation.

    """

    def setUp(self):
        self.base_init()
        self.base_vrfs = self.drive_data['dep_vrfs']
        self.base_zones = self.drive_data['dep_zones']
        self.vr_name = "keerthik-vr1"
        self.vrs = createSpecificVRInfo([self.vr_name])
        self.dhcpv6_config = self.drive_data['dhcpv6_config']



        self.update_deployment_profile(
             sp=self.sps[0], all_update=False, label_update=True, interfaces=[
                 "wan0", "wan1"], labels=[self.dep_labels[0], self.dep_labels[1]])
        self.update_deployment_profile(
             sp=self.sps[1], all_update=False, label_update=True, interfaces=[
                 "wan0", "wan1"], labels=[self.dep_labels[0], self.dep_labels[1]])
        

    def test_00_dhcpv6_setup(self):
        self.step.genStep('Delete segments and BIO')
        self.delete_segments()
        self.disable_vrf()
        self.removeBIO()
        self.step.genStep("VR Config %s" % self.dhcpv6_config)
        list(map(lambda x: self.vrs[0]['vr_sess'].execute(x,timeout=120), self.dhcpv6_config))

   



    def tearDown(self):
        pass