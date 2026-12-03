import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_dynamic_shaper_bandwidth_temp import SystemVXOADynamicShaperBandwidthTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_dynamic_shaper_bandwidth_in_edgeha,
    pytest.mark.test_tc03_dynamic_shaper_bandwidth_in_edgeha_halink_down
]
class Test03DynamicShaperBandwidthInEdgehaHalinkDown(SystemVXOADynamicShaperBandwidthTemp, TestCase):
    """
    VXOA-60132: test_tc03_dynamic_shaper_bandwidth_in_edgeha_halink_down
    1. Check HA status
    2. Bring down HA link interface on HA appliance
    3. Check the Alarm on both Appliances
    4. Bring UP HA link interface on HA appliance
    5. Check the Alarm cleared on both Appliances
    6. Bring down HA link interface on HA-peer appliance
    7. Check the Alarm on both Appliances
    8. Bring UP HA link interface on HA-peer appliance
    9. Check the Alarm cleared on both Appliances
    Feature Covered: Shaper , HA , VRF , VRRP , Dynamic Shaper
    author: Bharath.g-m
    """
    def init(self):
        pass

    def test_tc03_dynamic_shaper_bandwidth_in_edgeha_halink_down(self):
        self.checkHAStatus(self.spsessions[0])
        self.checkHAStatus(self.spsessions[1])
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.out_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.in_shaper, direction="inbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.out_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.in_shaper, direction="inbound")
        self.step.genStep('Bring down HA link interface on HA appliance')
        self.spsessions[0].execute("interface %s shutdown" % self.ha_link)
        time.sleep(120)


        alarm_json_data = applianceGet(RestURL.ALARM)
        logger.info(alarm_json_data)
        if not compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0440'))):
            assert_true("HASync peer is down" in str(alarm_json_data),"HASync peer is down Alarm raised")
        else:
            assert_true("Cluster peer unreachable" in str(alarm_json_data), "Cluster peer unreachable Alarm check")

        alarm_json_data = applianceGetBySp(RestURL.ALARM,self.sp2)
        logger.info(alarm_json_data)
        if not compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0440'))):
            assert_true("HASync peer is down" in str(alarm_json_data),"HASync peer is down Alarm raised")
        else:
            assert_true("Cluster peer unreachable" in str(alarm_json_data), "Cluster peer unreachable Alarm check")

        self.exp_shaper= self.out_shaper - self.int_bw
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.exp_shaper= self.out_shaper - self.int_bw - self.int_bw
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")

        self.step.genStep('Bring UP HA link interface on HA appliance')
        self.spsessions[0].execute("no interface %s shutdown" % self.ha_link)
        time.sleep(120)

        alarm_json_data = applianceGet(RestURL.ALARM)
        logger.info(alarm_json_data)
        if not compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0440'))):
            assert_false("HASync peer is down" in str(alarm_json_data),"HASync peer is down Alarm raised")
        else:
            assert_false("Cluster peer unreachable" in str(alarm_json_data), "Cluster peer unreachable Alarm check")

        alarm_json_data = applianceGetBySp(RestURL.ALARM,self.sp2)
        logger.info(alarm_json_data)
        if not compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0440'))):
            assert_false("HASync peer is down" in str(alarm_json_data),"HASync peer is down Alarm raised")
        else:
            assert_false("Cluster peer unreachable" in str(alarm_json_data), "Cluster peer unreachable Alarm check")

        self.checkHAStatus(self.spsessions[0])
        self.checkHAStatus(self.spsessions[1])
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.out_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.in_shaper, direction="inbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.out_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.in_shaper, direction="inbound")

        self.step.genStep('Bring down HA link interface on HA-peer appliance')
        self.spsessions[1].execute("interface %s shutdown" % self.ha_link)
        time.sleep(120)


        alarm_json_data = applianceGetBySp(RestURL.ALARM,self.sp2)
        logger.info(alarm_json_data)
        if not compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0440'))):
            assert_true("HASync peer is down" in str(alarm_json_data),"HASync peer is down Alarm raised")
        else:
            assert_true("Cluster peer unreachable" in str(alarm_json_data), "Cluster peer unreachable Alarm check")

        alarm_json_data = applianceGet(RestURL.ALARM)
        logger.info(alarm_json_data)
        if not compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0440'))):
            assert_true("HASync peer is down" in str(alarm_json_data),"HASync peer is down Alarm raised")
        else:
            assert_true("Cluster peer unreachable" in str(alarm_json_data), "Cluster peer unreachable Alarm check")

        self.exp_shaper= self.out_shaper - self.int_bw
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")
        self.exp_shaper= self.out_shaper - self.int_bw - self.int_bw
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.exp_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.exp_shaper, direction="inbound")

        self.step.genStep('Bring UP HA link interface on HA-peer appliance')
        self.spsessions[1].execute("no interface %s shutdown" % self.ha_link)
        time.sleep(120)

        alarm_json_data = applianceGetBySp(RestURL.ALARM,self.sp2)
        logger.info(alarm_json_data)
        if not compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0440'))):
            assert_false("HASync peer is down" in str(alarm_json_data),"HASync peer is down Alarm raised")
        else:
            assert_false("Cluster peer unreachable" in str(alarm_json_data), "Cluster peer unreachable Alarm check")

        alarm_json_data = applianceGet(RestURL.ALARM)
        logger.info(alarm_json_data)
        if not compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0440'))):
            assert_false("HASync peer is down" in str(alarm_json_data),"HASync peer is down Alarm raised")
        else:
            assert_false("Cluster peer unreachable" in str(alarm_json_data), "Cluster peer unreachable Alarm check")

        time.sleep(30)
        self.checkHAStatus(self.spsessions[0])
        self.checkHAStatus(self.spsessions[1])
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.out_shaper, direction="outbound")
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.in_shaper, direction="inbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.out_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.in_shaper, direction="inbound")
    def tearDown(self):
        try:
            self.step.genStep('Stop flow')
            self.spsessions[0].execute("no interface %s shutdown" % self.ha_link)
            self.spsessions[1].execute("no interface %s shutdown" % self.ha_link)
            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
