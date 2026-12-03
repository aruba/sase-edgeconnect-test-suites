import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_ha_vxoa_overlay_new_temp import SystemHAVXOAOverlayNewTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_common_vrf,
    pytest.mark.ha_overlay_tunnel_vrf_mini_new,
    pytest.mark.TestAAHAHATearDownVRFNew
]
class TestZZHAHATearDownVRF(SystemHAVXOAOverlayNewTemp, TestCase):
    """
    VXOA-62957: Unconfigure HA between two appliances and verify HA rules gone with disable vrf
    author: mchavda
    Feature: edge ha with vrf
    """
    def init(self):
        pass

    def test_ZZHAHATearDownVRF(self):
        location = {
                "address": "Bnglr",
                "address2": "Bnglr",
                "city": "Bnglr",
                "country": "India",
                "state": "Karnataka",
                "zipCode": "1234"
            }
        self.step.genInfo('Restore 12000 IPsec UPD port for all appliances')
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[0],
                           {"location": location, "overlaySettings": {"ipsecUdpPort": "12000"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[0],
                           {"location": location, "overlaySettings": {"ipsecUdpPort": "12000"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[0],
                           {"location": location, "overlaySettings": {"ipsecUdpPort": "12000"}})

        self.deleteHAgroup()
        self.delSubnet()

        time.sleep(20)
        self.step.genInfo("Verify inbound port forwarding rules gone after HA deployment unconfigured")
        self.spsessions[0].execute("no cli session paging enable")
        output = ""
        for i in range(10):
            output = self.spsessions[0].execute("show system dnat-rules")
            if self.ecva_wan0 in output:
                time.sleep(5)
            else:
                break
        assert_false(self.ecva_wan0 in output)

        #self.restoreLabels()
        self.delete_segments()
        self.disable_vrf()







