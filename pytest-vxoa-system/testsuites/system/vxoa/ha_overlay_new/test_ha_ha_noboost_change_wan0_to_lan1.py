import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_ha_vxoa_overlay_new_temp import SystemHAVXOAOverlayNewTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_common_new,
    pytest.mark.test_ha_ha_noboost_change_wan0_to_lan1,
    pytest.mark.skip()
]
class TestHAHANoBoostChangeWan0ToLan1(SystemHAVXOAOverlayNewTemp, TestCase):
    """
    VXOA-48304: Configure HA between two appliances, change Link interface from wan1 to lan1, verify function works
    author: ytan
    """
    def init(self):
        self.bonding_policy = 1

    def test_ha_ha_noboost_change_wan0_to_lan1(self):
        self.configureHA()
        #self.configureInternalSubnet()
        time.sleep(10)

        self.addSubnet()
        self.createOverlay()
        time.sleep(10)
        self.waitForallPTTunnelsup(self.spsessions[0])
        self.modifyHA()
        time.sleep(10)
        self.verifyIPSLAchanged()
        time.sleep(10)
        self.waitForallPTTunnelsup(self.spsessions[0])
        self.before()
        self.send_Traffic_Ping(self.tgs[0], self.tgs[1])
        self.verifyFlow()

        self.configureTG()
        self.waitForallPTTunnelsup(self.spsessions[0])
        self.send_PT_Traffic()
        self.verifyPTFlow()
        self.after()

    def verifyIPSLAchanged(self):
        self.step.genStep("Verify IPSLA configuration changed.")
        for i in range(2):
            self.spsessions[i].execute("no cli session paging enable")
            output = self.spsessions[i].execute("show ip-tracking ipsla-if-debug")
            # 8.1.7 is different from 8.1.9, there is an old ipsla rule after HA changed to new interface
            # assert_true("wan1.10" not in output)
            assert_true("lan1.10" in output)

    def modifyHA(self, interface_name="lan1"):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].endswith('C')][0]['id']
        a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne)
        c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne)
        a_deployment['sysConfig']['haIf'] = interface_name
        c_deployment['sysConfig']['haIf'] = interface_name
        a_deployment['modeIfs'][2]["ifName"] = interface_name
        a_deployment['modeIfs'][3]["ifName"] = interface_name
        c_deployment['modeIfs'][2]["ifName"] = interface_name
        c_deployment['modeIfs'][3]["ifName"] = interface_name

        #postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne, a_deployment)
        #postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne, c_deployment)
        # postGmsRestSession(GmsRestURL.HAGROUPS, {
        #     "0": {"appliances": [{"nePk": a_ne, "haIf": interface_name}, {"nePk": c_ne, "haIf": interface_name}],
        #           "subnet": self.tb_para['ha_subnet']}})

        time.sleep(20)
        self.step.genInfo("Modify label on deployment for HA deployment")

        # self.spsessions[0].execute("no cli session paging enable")
        # output = self.spsessions[0].execute("show running-config")
        # interface = filter(lambda x: x.strip().startswith('system router rtr') and x.strip().endswith('create interface %s wan' % interface_name), output.split('\r\n'))[0].split()[2]
        # self.spsessions[0].execute("system router %s ip <redacted-ip> label 2" % interface)
        # self.spsessions[1].execute("no cli session paging enable")
        # output = self.spsessions[1].execute("show running-config")
        # interface = filter(lambda x: x.strip().startswith('system router rtr') and x.strip().endswith('create interface %s wan' % interface_name), output.split('\r\n'))[0].split()[2]
        # self.spsessions[1].execute("system router %s ip <redacted-ip> label 1" % interface)

    def tearDown_Case(self):
        self.modifyHA(interface_name="wan1")
