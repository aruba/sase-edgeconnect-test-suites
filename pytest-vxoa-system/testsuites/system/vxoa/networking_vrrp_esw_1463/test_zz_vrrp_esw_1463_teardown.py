import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.networking_vrrp_esw_1463,
    pytest.mark.test_zz_vrrp_esw_1463_teardown
]
class testZZVrrpEsw1463TearDown(SystemVxoaVRRPTempESW1463, TestCase):
    """
    Steps:--
        1. Remove BIO
        2. Remove the segments & Disable Vrf
        3. Remove Zones

    Jira Id :-- VXOA-79800
    author: vikas
    Category/group:VRRP
    Feature:VRRP
    CFD: TE-1357
    Supported version: <redacted-ip>


    """
    def setUp(self):
        self.init()
        self.segments_used = self.drive_data['all_segments']
        self.zones_used = self.drive_data['all_zones']
        self.base_vrfs = ["Default", "Default", "Default", "Default", "Default", "Default", "Default", "Default",
                          "Default", "Default"]
        self.base_zones = ["Default", "Default", "Default", "Default", "Default", "Default", "Default", "Default",
                           "Default", "Default"]

    def test_zz_vrrp_esw_1463_teardown(self):
        self.step.genStep("Update the Deployment Profile for ECVA , ECVB & ECVC")
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, ip_update=True, interfaces=['lan0'],
                                           ips=[self.tb_params['ecva-lan0-ip']], vrfs=['Default'],
                                           zone_update=True)
        self.update_deployment_profile_vrf(sp=self.sps[1], all_update=False, ip_update=True, interfaces=['lan0'],
                                           ips=[self.tb_params['ecvb-lan0-ip']], vrfs=['Default'],
                                           zone_update=True)
        self.update_deployment_profile_vrf(sp=self.sps[2], all_update=False, interfaces=['lan0'], vrfs=["Default"]
                                           , zone_update=True)
        self.step.genStep("Remove if any Overlay is present, Delete any segement or Zones & Disable Vrf")
        self.removeBIO()
        self.delete_segments()
        self.delete_zones()
        self.disable_vrf()

    def tearDown(self):
        try:
            self.step.genInfo('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
