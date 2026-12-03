import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_dynamic_shaper_bandwidth_temp import SystemVXOADynamicShaperBandwidthTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_dynamic_shaper_bandwidth_in_edgeha,
    pytest.mark.test_tc01_dynamic_shaper_bandwidth_in_edgeha_wan_down
]
class Test01DynamicShaperBandwidthInEdgehaWanDown(SystemVXOADynamicShaperBandwidthTemp, TestCase):
    """
    VXOA-60130: test_tc01_dynamic_shaper_bandwidth_in_edgeha_wan_down
    1. Check for the HA Status
    2. Bring down 1 WAN interface on first appliance
    3. Bring UP 1 WAN interface on first appliance
    4. Bring down all WAN interface on first appliance
    5. Bring down all WAN interface on Both HA appliance
    6. Bring UP 1 WAN interface on Second appliance
    7. Bring UP 1 WAN interface on first appliance
    8. Bring UP all WAN interface on first appliance
    9. Check for dynamic shaper configurations after each steps
    Feature Covered: Shaper , HA , VRF , VRRP , Dynamic Shaper
    author: Bharath.g-m
    """
    def init(self):
        pass

    def test_tc01_dynamic_shaper_bandwidth_in_edgeha_wan_down(self):
        self.checkHAStatus(self.spsessions[0])
        self.checkHAStatus(self.spsessions[1])
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.out_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.in_shaper, direction="inbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.out_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.in_shaper, direction="inbound")
        self.step.genStep('Bring down 1 WAN interface on first appliance')
        self.spsessions[0].execute("interface %s shutdown" % self.dep_interfaces[0])
        time.sleep(30)
        self.exp_shaper= self.out_shaper - self.int_bw
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.step.genStep('Bring UP 1 WAN interface on first appliance')
        self.spsessions[0].execute("no interface %s shutdown" % self.dep_interfaces[0])
        time.sleep(30)
        self.exp_shaper = self.out_shaper
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.step.genStep('Bring down all WAN interface on first appliance')
        self.spsessions[0].execute("interface %s shutdown" % self.dep_interfaces[0])
        self.spsessions[0].execute("interface %s shutdown" % self.dep_interfaces[1])
        time.sleep(30)
        self.exp_shaper = self.out_shaper - self.int_bw - self.int_bw
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.step.genStep('Bring down all WAN interface on Both appliance')
        self.spsessions[1].execute("interface %s shutdown" % self.dep_interfaces[0])
        time.sleep(30)
        self.exp_shaper = self.out_shaper
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.step.genStep('Bring UP 1 WAN interface on Second appliance')
        self.spsessions[1].execute("no interface %s shutdown" % self.dep_interfaces[0])
        time.sleep(30)
        self.exp_shaper = self.out_shaper - self.int_bw - self.int_bw
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.step.genStep('Bring UP 1 WAN interface on first appliance')
        self.spsessions[0].execute("no interface %s shutdown" % self.dep_interfaces[0])
        time.sleep(30)
        self.exp_shaper = self.out_shaper - self.int_bw
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.step.genStep('Bring UP all WAN interface on first appliance')
        self.spsessions[0].execute("no interface %s shutdown" % self.dep_interfaces[1])
        time.sleep(30)
        self.exp_shaper = self.out_shaper
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
    def tearDown(self):
        try:
            self.step.genStep('Stop flow')
            self.spsessions[0].execute("no interface %s shutdown" % self.dep_interfaces[0])
            self.spsessions[0].execute("no interface %s shutdown" % self.dep_interfaces[1])
            self.spsessions[1].execute("no interface %s shutdown" % self.dep_interfaces[0])
            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

