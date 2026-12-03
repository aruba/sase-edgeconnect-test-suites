import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_ha_vxoa_overlay_new_temp import SystemHAVXOAOverlayNewTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_common_vrf,
    pytest.mark.ha_overlay_tunnel_vrf_mini_new,
    pytest.mark.TestAAHAHASetupVRFNew
]
class TestAAHAHASetupVRF(SystemHAVXOAOverlayNewTemp, TestCase):
    """
    VXOA-62953: Configure HA between two appliances using following configuration with vrf enabled
    author: mchavda
    Feature: edge ha with vrf
    """
    def init(self):
        pass

    def test_AAHAHASetupVRF(self):
        self.step.genStep('Configure label, firewal mode for appliance interfaces')
        self.update_deployment_profile(sp=self.sps[0], all_update=False, label_update=True, fwmode_update=True,
                                       labels=self.app1_labels, fwmodes=self.app1_fwmodes,
                                       interfaces=self.app1_interfaces, zones=self.app1_zones)
        self.update_deployment_profile(sp=self.sps[1], all_update=False, label_update=True, fwmode_update=True,
                                       labels=self.app2_labels, fwmodes=self.app2_fwmodes,
                                       interfaces=self.app2_interfaces, zones=self.app2_zones)
        self.update_deployment_profile(sp=self.sps[2], all_update=False, label_update=True, fwmode_update=True,
                                       labels=self.app3_labels, fwmodes=self.app3_fwmodes,
                                       interfaces=self.app3_interfaces, zones=self.app3_zones)
        # self.startOverlayManager() By default tunnels are created using IPsec UPD
        location = {
                "address": "Bnglr",
                "address2": "Bnglr",
                "city": "Bnglr",
                "country": "India",
                "state": "Karnataka",
                "zipCode": "1234"
            }
        self.step.genInfo('Configure 12030 IPsec UPD port for appliance-A')
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[0],
                           {"location": location,"overlaySettings": {"ipsecUdpPort": "12030"}})
        self.step.genInfo('Configure 12050 IPsec UPD port for appliance-B')
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[1],
                           {"location": location, "overlaySettings": {"ipsecUdpPort": "12050"}})
        self.step.genInfo('Configure 12040 IPsec UPD port for appliance-C')
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[2],
                           {"location": location, "overlaySettings": {"ipsecUdpPort": "12040"}})
        self.step.genStep('Configure HA')
        self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1])
        time.sleep(60)

        self.step.genStep('Configure VRRP priority')
        self.restoreVRRPPriority()
        self.add_segments()
        time.sleep(120)
        self.enableSubnetSharing_vrf(self.sps)
        time.sleep(60)
