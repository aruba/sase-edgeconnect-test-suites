import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp

pytestmark = [
    pytest.mark.dhcp_relay_per_vrf,
    pytest.mark.test_zz_dhcp_relay_per_vrf_teardown
]
class TestzzDhcpRelayPerVrfTearDown(SystemVxoaDhcpRelayPerVrfTemp, TestCase):
    """
    Teardown for dhcp relay testcases.
    author: sselvarajan

    Cleanup the existing overlays.
    Disable VRF
    Delete segments
    """
    def init(self):
        base_dep_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.base_dep_data = copy.deepcopy(base_dep_data)
        base_dep_data_2 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.base_dep_data_2 = copy.deepcopy(base_dep_data_2)

    def test_dhcp_relay_per_vrf_teardown(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.step.genInfo(self.base_dep_data)
        validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, self.base_dep_data, self.sps[0])
        self.step.genInfo("%s" % validate)
        assert_true(not validate['err'])
        self.step.genInfo("Restoring deployment for {} with \n {}".format(self.sps[0]["name"], self.base_dep_data))
        appliancePostBySp(RestURL.DEPLOYMENT, self.base_dep_data, self.sps[0])
        self.step.genInfo(self.base_dep_data_2)
        validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, self.base_dep_data_2, self.sps[1])
        self.step.genInfo("%s" % validate)
        assert_true(not validate['err'])
        self.step.genInfo("Restoring deployment for {} with \n {}".format(self.sps[1]["name"], self.base_dep_data_2))
        appliancePostBySp(RestURL.DEPLOYMENT, self.base_dep_data_2, self.sps[1])
        if self.beyond9010:
            self.vrf_init()
            self.delete_segments()
            self.disable_vrf()

