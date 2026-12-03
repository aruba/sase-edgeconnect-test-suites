import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import clearpass_helper

pytestmark = [
    pytest.mark.radius_snooping,
    pytest.mark.test_tc99_radius_snooping_teardown
]
class TestTC99RadiusSnoopingTeardown(SystemVxoaRadiusSnoopingFeatureTemp, TestCase):
    """
    VXOA-73497: Teardown script for radius snooping testcases.
    author: rbaranwal
    """
    def init(self):
        pass

    def test_tc99_radius_snooping_teardown(self):
        # Delete sub interfaces added
        self.del_sub_interface(self.sps[0], self.subint_interfaces[0], self.subint_ips[0], vlan=self.subint_vlans[0])
        self.del_sub_interface(self.sps[0], self.subint_interfaces[1], self.subint_ips[1], vlan=self.subint_vlans[1])

        bio_id = self.get_overlay_id("Default")
        if bio_id:
            self.nepk1 = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
            self.nepk2 = self.gmsrest.getAppliancesNepk(self.sps[2]['name'])
            self.gmsrest.removeApplyOverlay(nepk=self.nepk1, overlayid=bio_id)
            self.gmsrest.removeApplyOverlay(nepk=self.nepk2, overlayid=bio_id)
            self.gmsrest.delOverlays(id=bio_id)

        # Delete Added Roles from orchestrator
        role_data = {"0": {"role_str": "default", "gpid": 0, "id": "0"},
                     "1": {"role_str": "unknown", "gpid": 65535, "id": "1"}
                     }
        postGmsRestSession(GmsRestURL.ROLES, role_data)

        self.cppm = clearpass_helper.Clearpass(self.clearpass_host, self.clearpass_client_id,
                                               self.clearpass_client_secret, self.clearpass_username,
                                               self.clearpass_password)
        self.cppm.cppm_delete_service_by_name("Clearpass Automation Wireless")
        self.cppm.cppm_delete_enf_policy_by_name("auto_enforcement_policy")
        self.cppm.cppm_delete_enf_profile_by_name("auto_enforcement_1")
        self.cppm.cppm_delete_enf_profile_by_name("auto_enforcement_2")

    def tearDown(self):
        self.step.genInfo("Skipping teardown")


