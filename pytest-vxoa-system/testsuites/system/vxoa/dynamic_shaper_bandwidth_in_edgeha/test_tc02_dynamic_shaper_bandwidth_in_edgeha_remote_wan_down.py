import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_dynamic_shaper_bandwidth_temp import SystemVXOADynamicShaperBandwidthTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_dynamic_shaper_bandwidth_in_edgeha,
    pytest.mark.test_tc02_dynamic_shaper_bandwidth_in_edgeha_remote_wan_down
]
class Test02DynamicShaperBandwidthInEdgehaRemoteWanDown(SystemVXOADynamicShaperBandwidthTemp, TestCase):
    """
    VXOA-60131: test_tc02_dynamic_shaper_bandwidth_in_edgeha_remote_wan_down
    1. Check HA Status
    2. Bring down 1 WAN interface on first appliance from remote end
    3. Check for dynamic shaper configurations after each steps
    4. Bring down 1 WAN interface on Second appliance from remote end
    5. Bring UP 1 WAN interface on first appliance from remote end
    6. Bring UP 1 WAN interface on Second appliance from remote end
    Feature Covered: Shaper , HA , VRF , VRRP , Dynamic Shaper
    author: Bharath.g-m
    """
    def init(self):
        pass

    def test_tc02_dynamic_shaper_bandwidth_in_edgeha_remote_wan_down(self):
        self.checkHAStatus(self.spsessions[0])
        self.checkHAStatus(self.spsessions[1])
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.out_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.in_shaper, direction="inbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.out_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.in_shaper, direction="inbound")
        ### Bring down 1 WAN interface on first appliance from remote end
        self.step.genInfo("Bring down 1 WAN interface on first appliance from remote end")
        self.wansession.execute("ifconfig %s down" % self.wanem_int[0])
        time.sleep(90)
        self.exp_shaper= self.out_shaper - self.int_bw
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        ### Bring down 1 WAN interface on Second appliance from remote end
        self.step.genInfo("Bring down 1 WAN interface on Second appliance from remote end")
        self.wansession.execute("ifconfig %s down" % self.wanem_int[1])
        time.sleep(90)
        self.exp_shaper = self.out_shaper- self.int_bw - self.int_bw
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        ### Bring UP 1 WAN interface on first appliance from remote end
        self.step.genInfo("Bring UP 1 WAN interface on first appliance from remote end")
        self.wansession.execute("ifconfig %s up" % self.wanem_int[0])
        time.sleep(30)
        self.exp_shaper = self.out_shaper - self.int_bw
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        ### Bring UP 1 WAN interface on Second appliance from remote end
        self.wansession.execute("ifconfig %s up" % self.wanem_int[1])
        self.step.genInfo("Bring UP 1 WAN interface on Second appliance from remote end")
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
            self.wansession.execute("ifconfig %s up" % self.wanem_int[0])
            self.wansession.execute("ifconfig %s up" % self.wanem_int[1])
            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)