import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_dynamic_shaper_bandwidth_temp import SystemVXOADynamicShaperBandwidthTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_dynamic_shaper_bandwidth_in_edgeha,
    pytest.mark.test_tc04_dynamic_shaper_bandwidth_in_standalone_remote_wan_down
]
class Test04DynamicShaperBandwidthInStandaloneRemoteWanDown(SystemVXOADynamicShaperBandwidthTemp, TestCase):
    """
    VXOA-60133: test_tc04_dynamic_shaper_bandwidth_in_standalone_remote_wan_down
    1. Configure Dynamic shaper bandwidth in standalone appliance
    2. Bring down 1 WAN interface on standalone appliance from remote end
    3. Bring down 2nd WAN interface on standalone appliance from remote end
    4. Bring UP 1 WAN interface on first appliance from remote end
    5. Bring UP 1 WAN interface on Second appliance from remote end
    Feature Covered: Shaper , HA , VRF , VRRP , Dynamic Shaper
    author: Bharath.g-m
    """
    def init(self):
        pass

    def test_tc04_dynamic_shaper_bandwidth_in_standalone_remote_wan_down(self):
        json_data = getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK % self.nepks[2])
        json_data["sysConfig"]["maxBW"] = self.out_shaper
        json_data["sysConfig"]["maxInBW"] = self.in_shaper
        json_data["sysConfig"]["maxInBWEnabled"] = True
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepks[2], json_data)

        self.checkShaper(self.spsessions[2], conf_rate=self.out_shaper, dyn_rate=self.out_shaper, direction="outbound")
        self.checkShaper(self.spsessions[2], conf_rate=self.in_shaper, dyn_rate=self.in_shaper, direction="inbound")

        ### Bring down 1 WAN interface on standalone appliance from remote end
        self.step.genInfo("Bring down 1 WAN interface on standalone appliance from remote end")
        self.wansession.execute("ifconfig %s down" % self.wanem_int[2])
        time.sleep(90)
        self.exp_shaper= self.out_shaper - self.int_bw
        self.checkShaper(self.spsessions[2], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[2], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        ### Bring down 2nd WAN interface on standalone appliance from remote end
        self.step.genInfo("Bring down 2nd WAN interface on standalone appliance from remote end")
        self.wansession.execute("ifconfig %s down" % self.wanem_int[3])
        time.sleep(90)
        self.exp_shaper = self.out_shaper- self.int_bw - self.int_bw
        self.checkShaper(self.spsessions[2], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[2], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")

        ### Bring UP 1 WAN interface on first appliance from remote end
        self.step.genInfo("Bring UP 1 WAN interface on first appliance from remote end")
        self.wansession.execute("ifconfig %s up" % self.wanem_int[2])
        time.sleep(30)
        self.exp_shaper = self.out_shaper - self.int_bw
        self.checkShaper(self.spsessions[2], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[2], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
       ### Bring UP 1 WAN interface on Second appliance from remote end
        self.wansession.execute("ifconfig %s up" % self.wanem_int[3])
        self.step.genInfo("Bring UP 1 WAN interface on Second appliance from remote end")
        time.sleep(30)
        self.exp_shaper = self.out_shaper
        self.checkShaper(self.spsessions[2], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[2], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
    def tearDown(self):
        try:
            self.step.genStep('Stop flow')
            self.wansession.execute("ifconfig %s up" % self.wanem_int[2])
            self.wansession.execute("ifconfig %s up" % self.wanem_int[3])
            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)