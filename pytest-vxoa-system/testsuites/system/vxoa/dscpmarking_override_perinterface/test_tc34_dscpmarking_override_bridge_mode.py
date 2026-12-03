import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc34_dscpmarking_override_bridge_mode
]
class TestDSCPMarkingBridgeMode(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-60016: Testcase to Verify per interface DSCP marking for appliance in bridge mode.
    author: rbaranwal
    """

    def init(self):
        self.existing_dscp = 'af11'
        self.new_dscp = 'cs6'

    def switchMode(self):
        self.step.genStep("Change to bridge mode on appliance")
        self.allspsessions[0].execute("system mode bridge ip %s 255.255.255.0 nexthop %s"%(self.tb_para["SP1_APPIP"], self.__getNextHop(self.tb_para["SP1_APPIP"])))
        self.allspsessions[0].execute("write memory")
        # Because of bug 31783, flowing steps were added.
        time.sleep(90)
        self.reboot()
        self.allspsessions[0] = ApplianceSession(self.sps[0])
        self.spsession[self.sps[0]['name']] = self.allspsessions[0]

    def __getNextHop(self, ip):
        return '.'.join(re.split(r'\.',ip)[0:3]) + ".1"

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]

    def __generateTgIp(self,ip_sp, ip_tg):
        return '.'.join(re.split(r'\.',ip_sp)[0:3]) + "." + re.split(r'\.',ip_tg)[3]

    def restoreTgNetwork(self):
        self.tg_client['tgsess'].execute(
            "ifdown %s" % self.tb_para['TG1_DP_IF'])
        self.tg_client['tgsess'].execute("ifconfig %s %s netmask 255.255.255.0 up" % (self.tb_para['TG1_DP_IF'], self.tb_para['TG1_DPIP']))
        self.tg_client['tgsess'].execute("ip route del default via %s dev eth1" % self.tb_para["SP1_APPIP"])
        self.tg_client['tgsess'].execute("ip route add default via %s dev eth1" % self.__generateTgIp(self.tb_para["TG1_DPIP"], self.tb_para["SP1_APPIP"]))


    def configTgNetwork(self):
        self.step.genStep("Change tga network configuration:")
        tgsess = self.tg_client['tgsess']
        self.tg_client['datapath_ip'] = self.__generateTgIp(self.tb_para["SP1_APPIP"],self.tb_para["TG1_DPIP"])
        tgsess.execute("ifdown %s" % self.tb_para['TG1_DP_IF'])
        tgsess.execute(
            "ifconfig %s %s netmask 255.255.255.0 up" % (self.tb_para['TG1_DP_IF'], self.tg_client['datapath_ip']))
        #tgsess.execute("ifdown eth1:1; ifup eth1:1")
        response = tgsess.execute("ip route")
        self.step.genInfo(response)
        self.routeCmds_tg1 = [x for x in response.splitlines() if 'default via' in x]
        for cmd in self.routeCmds_tg1:
            printCliError(tgsess.execute("ip route del %s" % cmd))

        ret = tgsess.execute("ip route add default via %s dev eth1" % self.tb_para["SP1_APPIP"])
        self.step.genInfo(ret)

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        response = self.allspsessions[0].execute("reboot")
        if "save first" in response:
            self.allspsessions[0].execute("yes")
        time.sleep(15)
        session.waitForAppliancesToReboot([self.allspsessions[0]])
        self.allspsessions[0].close()
        self.step.genInfo("Sleep 90 seconds.")
        time.sleep(90)



    def test_tc34_dscpmarking_override_bridge_mode(self):
        self.orig_config=self.getOrigModeConfig()
        self.switchMode()
        self.configTgNetwork()
        self.configurePassthroughShaped()
        self.AddDSCPOverride('bvi0', self.existing_dscp, self.new_dscp, sp=self.sp1)
        for ecn_bit, existing_tosVal in [('0','28'),('1','29'),('2','2A'),('3','2B')]:
            capdata = self.PingandCaptureJson(pingwith_tos=existing_tosVal,
                                              capture_src=self.tg_client['datapath_ip'],
                                              capture_dst=self.tg_server['datapath_ip'], filter_icmp_len=916)
            exp_dscp_val = self.dscp_map[self.new_dscp]['decimal']
            self.verifyCaptureDSCPvalues(capdata, exp_dscp_val, ecn_bit)

            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'QoS',
                 'flow_field': 'Per Interface DSCP',
                 'value': 'Yes'
                 },
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'Tx Action',
                 'value': 'Passthrough_wan0'
                 }
            ]
            assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                              sp=self.sp1, port=0,
                                              multiple_details=True, expected_flow_details=expected_flow_details))
            expected_flow_details = [{
                'section': 'General',
                'sub_section': 'QoS',
                'flow_field': 'WAN RX DSCP',
                'value': self.new_dscp + " (ecn:%s)" % ecn_bit
            }]
            assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                              sp=self.sp2, port=0, multiple_details=True,
                                              expected_flow_details=expected_flow_details))
            self.stophping3(self.tg_client)

        logging.info("Test Completed")

    def tearDown(self):
        self.stophping3(self.tg_client)
        self.step.genStep("Delete the created route policy")
        self.allspsessions[0].execute("no route-map map1 10")
        self.allspsessions[1].execute("no route-map map1 10")
        self.cleanupFiles()
        self.restoreTgNetwork()
        list(map(lambda x: self.allspsessions[0].execute(x), self.orig_config))
        time.sleep(15)
        list(map(lambda x: x.execute("write memory"), self.allspsessions))
        self.reboot()
        self.update_deployment_profile(sp=self.sp1)










