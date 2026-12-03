import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_dynamic_shaper_bandwidth_temp import SystemVXOADynamicShaperBandwidthTemp


pytestmark = [
    pytest.mark.systemtest_vxoa_dynamic_shaper_bandwidth_in_edgeha,
    pytest.mark.test_zz_dynamic_shaper_bandwidth_in_edgeha_teardown
]
class TestZzDynamicShaperBandwidthInEdgehaTeardown(SystemVXOADynamicShaperBandwidthTemp, TestCase):
    """
    VXOA-60134: test_zz_dynamic_shaper_bandwidth_in_edgeha_teardown
    1. Delete HA group
    2. remove and delete Overlays
    3. delete template group
    4. delete segments
    5. disable VRF
    author: Bharath.g-m
    """
    def init(self):
        pass

    def test_zz_dynamic_shaper_bandwidth_in_edgeha_teardown(self):
        self.step.genInfo('Restore 12000 IPsec UPD port for all appliances')
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[0],
                           {"overlaySettings": {"ipsecUdpPort": "12000"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[0],
                           {"overlaySettings": {"ipsecUdpPort": "12000"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[0],
                           {"overlaySettings": {"ipsecUdpPort": "12000"}})

        self.wansession.execute("ifconfig %s up" % self.wanem_int[0])
        self.wansession.execute("ifconfig %s up" % self.wanem_int[1])
        self.step.genStep("Remove overlay")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.deleteHAgroup()
        self.delSubnet()
        deleteGmsRestSession(GmsRestURL.DEFAULT_TEMPLATE_TEMPLATEGROUPS % self.template)
        time.sleep(20)
        self.step.genInfo("Verify inbound port forwarding rules gone after HA deployment unconfigured")
        self.delete_segments()
        self.disable_vrf()







