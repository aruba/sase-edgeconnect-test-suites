import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.networking_route_filter_mini_reg,
    pytest.mark.test_tc_999_teardown
]
class Test_TC_999_Teardown(SystemVxoaRouteFilterTemp, TestCase):
    """
    TC-999: Route Filter test cases Teardown;
    author: jhuang
    """
    def init(self):
        # Initialize settings
        self.init_subnet_sharing = 0
        self.init_bgp = 0
        self.init_ospf = 0
        self.init_tunnel = 0
        self.init_teardown = 1

    def after(self):
        self.step.genStep(("VR2 remove static ip routes: " + lab_credentials.get('ip_0107') + "/24 to " + lab_credentials.get('ip_0116') + "/24"))
        self.vrs[0]['vr_sess'].execute("", timeout=120)
        self.vrs[0]['vr_sess'].execute("conf t")
        for num in range(0, 21):
            self.vrs[0]['vr_sess'].execute(("no ip route 2.0.%s.0 255.255.255.0") % num)
        self.vrs[0]['vr_sess'].execute("end")
        self.vrs[0]['vr_sess'].execute("write")
        time.sleep(5)
        out2 = self.vrs[0]['vr_sess'].execute("sh run | i ip route 2.0.")
        self.step.genInfo(out2)

        self.step.genStep(("VR3 remove static ip routes: " + lab_credentials.get('ip_0126') + "/24 to " + lab_credentials.get('ip_0132') + "/24"))
        self.vrs[1]['vr_sess'].execute("", timeout=120)
        self.vrs[1]['vr_sess'].execute("conf t")
        for num in range(0, 21):
            self.vrs[1]['vr_sess'].execute(("no ip route 3.0.%s.0 255.255.255.0") % num)
        self.vrs[1]['vr_sess'].execute("end")
        self.vrs[1]['vr_sess'].execute("write")
        time.sleep(5)
        out3 = self.vrs[1]['vr_sess'].execute("sh run | i ip route 3.0.")
        self.step.genInfo(out3)

        self.step.genStep(("VR8 remove static ip routes: " + lab_credentials.get('ip_0269') + "/24 to " + lab_credentials.get('ip_0287') + "/24"))
        self.vrs[3]['vr_sess'].execute("", timeout=120)
        self.vrs[3]['vr_sess'].execute("conf t")
        for num in range(0, 21):
            self.vrs[3]['vr_sess'].execute(("no ip route 8.0.%s.0 255.255.255.0") % num)
        self.vrs[3]['vr_sess'].execute("end")
        self.vrs[3]['vr_sess'].execute("write")
        time.sleep(5)
        out8 = self.vrs[3]['vr_sess'].execute("sh run | i ip route 8.0.")
        self.step.genInfo(out8)

        self.step.genStep(("VR9 remove static ip routes: " + lab_credentials.get('ip_0386') + "/24 to " + lab_credentials.get('ip_0401') + "/24"))
        self.vrs[4]['vr_sess'].execute("", timeout=120)
        self.vrs[4]['vr_sess'].execute("conf t")
        for num in range(0, 21):
            self.vrs[4]['vr_sess'].execute(("no ip route 9.0.%s.0 255.255.255.0") % num)
        self.vrs[4]['vr_sess'].execute("end")
        self.vrs[4]['vr_sess'].execute("write")
        time.sleep(5)
        out9 = self.vrs[4]['vr_sess'].execute("sh run | i ip route 9.0.")
        self.step.genInfo(out9)

    def test_TC_999_Teardown(self):
        self.systemVxoaRouteFilterTemp()
