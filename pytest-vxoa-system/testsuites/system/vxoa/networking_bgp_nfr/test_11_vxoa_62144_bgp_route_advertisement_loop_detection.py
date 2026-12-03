import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_62144,
    pytest.mark.bgp_nfr,
    pytest.mark.systemtest_bgp_enhancements,
    pytest.mark.test_11_vxoa_62144_bgp_route_advertisement_loop_detection
]
class test_11_vxoa_62144_bgp_route_advertisement_loop_detection(SystemVxoaBGPCFD, TestCase):
    '''
    VXOA-61779 New UI changes for BGP and OSPF Pages
    (NFR-594) VXOA-54944:Need route advertisement loop detection

    Verify route advertisement loop detection
    author: sselvarajan
    '''
    def init(self):
        self.appliance = ApMgmGlobals.getApplianceByIndex('b')
        self.appliance_config = {'asn': '100', 'rtr_id': (lab_credentials.get('ip_0013'))}
        self.vr_names = ['VR4', 'VR5']
        self.tg_names = []
        self.nh_vr4 = self.tb_params['tgb2-eth1']
        self.nh_vr5 = self.tb_params['VR6-G1']

    def test_11_vxoa_62144_bgp_route_advertisement_loop_detection(self):
        self.step.genStep("Configure BGP route advertisement loop detection interval[900s] and max updates [6]")
        data = {"adv_loop_max_updates": 6, "adv_loop_interval": "900"}
        self.Configure_Loop_Detection(self.appliance, **data)
        time.sleep(200)
        self.verify_update_limit_and_prefix(self.spsessions[1], "6")
        self.step.genStep("Configure same static routes on both vr4 and vr5")
        cmd_vr4 = ("ip route " + lab_credentials.get('ip_1481') + " 255.255.255.0 {}").format(self.nh_vr4)
        cmd_vr5 = ("ip route " + lab_credentials.get('ip_1481') + " 255.255.255.0 {}").format(self.nh_vr5)
        for i in range(12):
            if (i % 2) == 0:
                self.add_static_route_in_vr(self.vrs[0], cmd_vr4)
                self.add_static_route_in_vr(self.vrs[1], cmd_vr5)
                time.sleep(60)
            else:
                self.add_static_route_in_vr(self.vrs[0], cmd_vr4, delete=True)
                self.add_static_route_in_vr(self.vrs[1], cmd_vr5, delete=True)
                time.sleep(60)
        self.step.genStep("Verify Major Alarm raised for Excessive route advertisement updates detected")
        for num in range(0, 6):
            count = num
            output = self.spsessions[1].execute('sh alarms outstanding')
            if output.count("Excessive route advertisement updates detected") >= 1:
                break
            elif count <= 4:
                time.sleep(10)
            else:
                assert_false("No major alarm detected for excessive route advertisement update")
        self.step.genStep(("Verify Prefix " + lab_credentials.get('ip_1481') + "/24 using cli show routing summary"))
        self.verify_update_limit_and_prefix(self.spsessions[1], "6", (lab_credentials.get('ip_1481') + "/24"))
        self.step.genStep("Configure BGP route advertisement loop detection interval[600s] and max updates [100]")
        data = {"adv_loop_max_updates": 100, "adv_loop_interval": "600"}
        self.Configure_Loop_Detection(self.appliance, **data)
        time.sleep(10)
        self.verify_update_limit_and_prefix(self.spsessions[1], "100", (lab_credentials.get('ip_1481') + "/24"))
        self.step.genStep("Sending updates less than configured loop max update[100]")
        for i in range(4):
            if (i % 2) == 0:
                self.add_static_route_in_vr(self.vrs[0], cmd_vr4)
                self.add_static_route_in_vr(self.vrs[1], cmd_vr5)
                time.sleep(60)
            else:
                self.add_static_route_in_vr(self.vrs[0], cmd_vr4, delete=True)
                self.add_static_route_in_vr(self.vrs[1], cmd_vr5, delete=True)
                time.sleep(60)
        self.step.genStep("Verify no Major Alarm raised for Excessive route advertisement updates")
        for num in range(1, 10):
            count = num
            output = self.spsessions[1].execute('sh alarms outstanding')
            if output.count("Excessive route advertisement updates detected") != 1:
                time.sleep(10)
                break
            elif count <= 10:
                time.sleep(10)
            else:
                assert_false("Major alarm for excessive route advertisement updates should not be raised")
        self.step.genStep("Change BGP route advertisement loop detection interval[900s] and max updates [5]")
        new_data = {"adv_loop_max_updates": 5, "adv_loop_interval": "900"}
        self.Configure_Loop_Detection(self.appliance, **new_data)
        time.sleep(10)
        self.verify_update_limit_and_prefix(self.spsessions[1], "5", (lab_credentials.get('ip_1481') + "/24"))
        self.step.genStep("Configure same static routes on both vr4 and vr5")
        for i in range(12):
            if (i % 2) == 0:
                self.add_static_route_in_vr(self.vrs[0], cmd_vr4)
                self.add_static_route_in_vr(self.vrs[1], cmd_vr5)
                time.sleep(60)
            else:
                self.add_static_route_in_vr(self.vrs[0], cmd_vr4, delete=True)
                self.add_static_route_in_vr(self.vrs[1], cmd_vr5, delete=True)
                time.sleep(60)
        self.step.genStep("Verify Major Alarm raised for Excessive route advertisement updates detected")
        for num in range(0, 6):
            count = num
            output = self.spsessions[1].execute('sh alarms outstanding')
            if output.count("Excessive route advertisement updates detected") >= 1:
                break
            elif count <= 4:
                time.sleep(10)
            else:
                assert_false("No major alarm detected for excessive route advertisement update")

    def add_static_route_in_vr(self, vr, cmd, delete=False):
        if delete:
            cmd = "no " + cmd
        self.ConfigVR([cmd, 'exit'], VR=vr)

    def verify_update_limit_and_prefix(self, sp, update_limit, prefix=""):
        self.step.genStep("Get the present interval")
        data = sp.execute("show routing summary")
        values = re.search(r"curr cnt\: (\d*)\; next interval\: (\d*) secs\; update limit\: (\d*)", data)
        if update_limit != values[3]:
            assert_false("Route updates limit value mismatching. Expected value:{}, Current value:{}"
                         .format(update_limit, values[3]))
        self.step.genStep("Verified the configured max updates value {}".format(update_limit))
        if prefix != "":
            actual_prefix = re.search(r"Last prefix to alarm\: ((\d+\.){3}\d+\/\d+)", data)
            if prefix != actual_prefix[1]:
                assert_false("Prefix verification failed. Expected prefix: {}, Actual prefix: {}".
                             format(prefix, actual_prefix))
        if values[1] != "0":
            self.step.genStep("wait for the current count to reset")
            time.sleep(int(values[2]))
