import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_port_scan,
    pytest.mark.datapath_portscan,
    pytest.mark.test_bridge_mode_port_scan
]
class TestBridgeModePortScan(SystemVxoaPortScanTemp, TestCase):
    """
    VXOA-46615: Test portscan in Bridge Mode
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "show_queue"
        self.wanIPs = [self.tb_para["SP1_APPIP"], self.tb_para["SP3_APPIP"]]
        self.gms_ip = GmsTestGlobals.getGMSHost()['mgmt_addr']

    def systemVxoaPortScanTemp(self):
        self.target_mode = 'bridge'
        self.beyond817 = compareApplianceVersion(self.spsessions[0], '8.1.9')
        self.bonding_enabled = False
        self.reboot_required = True
        self.step.genStep("Get original mode configuration commands.")
        self.cmds = self.getOrigModeConfig()
        self.step.genInfo("Original mode configuration commands: %s." % self.cmds)
        # Switch appliance from current mode to target mode
        self.switchMode()
        time.sleep(15)

        self.step.genStep("Verify reboot is required or not: %s." % self.reboot_required)
        response = self.spsessions[0].execute("show system")
        assert_equal("REBOOT REQUIRED" in response, self.reboot_required)
        if self.reboot_required:
        #if self.beyond817:
            self.rebootSP(self.spsessions[0])

        self.step.genStep("Verify appliance switches to %s mode." % self.target_mode)
        self.step.genStep("Verify bonding is enabled: %s." % self.bonding_enabled)
        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(self.target_mode, sys_info['System Mode'])
        assert_equal('yes' if self.bonding_enabled else 'no', sys_info['Bonding Enabled'])
        self.step.genStep("Config labels on appliances")
        self.connectGms()
        time.sleep(30)
        self.configLabelsOnSP()
        self.spsessions[0].execute("interface wan0 label 1")
        self.spsessions[0].execute("interface wan1 label 2")
        self.spsessions[0].execute("system mode bridge bvi0 inbound-max-bw 4000")
        self.spsessions[0].execute("system mode bridge bvi0 outbound-max-bw 4000")
        self.spsessions[0].execute("system mode bridge bvi1 inbound-max-bw 4000")
        self.spsessions[0].execute("system mode bridge bvi1 outbound-max-bw 4000")
        self.spsession_shell = ApplianceSession(self.sps[0])
        applianceCliToShell(self.spsession_shell)
        self.configACLPolicy()
        self.configOverlay()
        self.abortSendTraffics()
        self.clearFlows()
        time.sleep(30)
        self.verifyProcess()

    def test_bridge_mode_port_scan(self):
        self.systemVxoaPortScanTemp()

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]

    def switchMode(self):
        self.step.genStep("Switch appliance from Router to Dual bridge mode.")
        ip1 = self.wanIPs[0]
        ip2 = self.wanIPs[1]
        self.spsessions[0].execute(
            "system mode bridge ip %s /24 nexthop %s second-ip %s /24 second-nexthop %s " % (ip1, self.tb_para['WANEM_DPIP1'], ip2, self.tb_para['WANEM2_DPIP1']))
        self.spsessions[0].execute("write memory")
        #self.rebootSP(self.spsessions[0])
        self.configTgNetwork()

    def verifyProcess(self):
        self.step.genInfo("Get state first")
        enque_ori = self.get_queue(spsession=self.spsessions[0], vericolumn="Enqueue-lowque", veriqueue="low")
        self.step.genInfo(enque_ori)
        self.verifyFlowEmpty()
        self.sendNmapTraffic()
        enque_ori1 = self.get_queue(spsession=self.spsessions[0], vericolumn="Enqueue-lowque", veriqueue="low")
        self.sendNmapTraffic()
        time.sleep(3)
        self.step.genInfo("Get state second")
        enque_cur = self.get_queue(spsession=self.spsessions[0], vericolumn="Enqueue-lowque", veriqueue="low")
        self.step.genInfo(enque_cur)

        assert_true(sum(enque_ori) < sum(enque_cur))
        assert_true(sum(enque_ori1) < sum(enque_cur))
        self.sendNmapTraffic()
        self.sendNmapTraffic()
        self.sendNmapTraffic()
        time.sleep(5)
        high_fullque_cur = self.get_queue(spsession=self.spsessions[0], vericolumn="Full-lowque", veriqueue="high")
        assert_equal(0, high_fullque_cur[0])
        low_fullque_cur = self.get_queue(spsession=self.spsessions[0], vericolumn="Full-lowque", veriqueue="low")
        assert_false(sum(low_fullque_cur) == 0)

    def configTgNetwork(self):
        self.step.genStep("Change tga network configuration:")
        # ifcfg_eth1_1_content_new = []
        # ifcfg_eth1_1_content_new.append("TYPE=Ethernet")
        # ifcfg_eth1_1_content_new.append("DEVICE=eth1:1")
        # ifcfg_eth1_1_content_new.append("HWADDR=00:0c:29:25:72:7b")
        # ifcfg_eth1_1_content_new.append("BOOTPROTO=static")
        # ifcfg_eth1_1_content_new.append("NETMASK=255.255.255.0")
        # ifcfg_eth1_1_content_new.append("IPADDR=<redacted-ip>")
        # ifcfg_eth1_1_content_new.append("ONBOOT=yes")
        # ifcfg_eth1_1_content_new.append("IPV6INIT=no")
        # ifcfg_eth1_1_content_new.append("GATEWAY=<redacted-ip>")
        # ifcfg_eth2_1_content_new = []
        # ifcfg_eth2_1_content_new.append("TYPE=Ethernet")
        # ifcfg_eth2_1_content_new.append("DEVICE=eth2:1")
        # ifcfg_eth2_1_content_new.append("HWADDR=00:0c:29:25:72:85")
        # ifcfg_eth2_1_content_new.append("BOOTPROTO=static")
        # ifcfg_eth2_1_content_new.append("NETMASK=255.255.255.0")
        # ifcfg_eth2_1_content_new.append("IPADDR=<redacted-ip>")
        # ifcfg_eth2_1_content_new.append("ONBOOT=yes")
        # ifcfg_eth2_1_content_new.append("IPV6INIT=no")
        # ifcfg_eth2_1_content_new.append("GATEWAY=<redacted-ip>")
        # self.tga['tgsess'].execute(
        #     "echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%s" % ("\r".join(ifcfg_eth1_1_content_new), "1:1"))
        # self.tga['tgsess'].execute("ifdown eth%s" % 1)
        # self.tga['tgsess'].execute("ifup eth%s" % 1)
        # self.tga['tgsess'].execute(
        #     "echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%s" % ("\r".join(ifcfg_eth2_1_content_new), "2:1"))
        # self.tga['tgsess'].execute("ifdown eth%s" % 2)
        # self.tga['tgsess'].execute("ifup eth%s" % 2)

        self.tga['tgsess'].execute(("ip addr add " + lab_credentials.get('ip_1326') + "/24 dev eth1 label eth1:1"))
        self.tga['tgsess'].execute("ip link set eth1 up")
        self.tga['tgsess'].execute(("ip addr add " + lab_credentials.get('ip_1335') + "/24 dev eth2 label eth2:1"))
        self.tga['tgsess'].execute("ip link set eth2 up")

        self.tga['tgsess'].execute(("route add -net " + lab_credentials.get('ip_2219') + " gw " + lab_credentials.get('ip_2255') + " netmask 255.255.0.0 dev eth0"))
        self.tga['tgsess'].execute(("route add -net " + lab_credentials.get('ip_2124') + " gw " + lab_credentials.get('ip_2255') + " netmask 255.255.0.0 dev eth0"))

        response = self.tga['tgsess'].execute("ip route")
        self.step.genInfo(response)
        list(map(lambda x: self.tga['tgsess'].execute("ip route del %s" % x),
            [x for x in response.splitlines() if 'default via' in x]))
        self.tga['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_2255') + " dev eth0"))
        self.tga['tgsess'].execute(("ip route add " + lab_credentials.get('ip_1333') + "/32 via %s dev eth1:1") % self.wanIPs[0])
        self.tga['tgsess'].execute(("ip route add " + lab_credentials.get('ip_1340') + "/32 via %s dev eth2:1") % self.wanIPs[1])
        self.step.genInfo(self.tga['tgsess'].execute("ip route"))

    def restoreTgNetwork(self):
        self.step.genInfo("Restore tg")
        self.tga['tgsess'].execute("rm -rf /etc/sysconfig/network-scripts/ifcfg-eth%s" % '1:1')
        self.tga['tgsess'].execute("rm -rf /etc/sysconfig/network-scripts/ifcfg-eth%s" % '2:1')
        self.tga['tgsess'].execute(("route add -net " + lab_credentials.get('ip_2219') + " gw " + lab_credentials.get('ip_2255') + " netmask 255.255.0.0 dev eth0"))
        self.tga['tgsess'].execute(("route add -net " + lab_credentials.get('ip_2124') + " gw " + lab_credentials.get('ip_2255') + " netmask 255.255.0.0 dev eth0"))
        response = self.tga['tgsess'].execute("ip route")
        list(map(lambda x: self.tga['tgsess'].execute("ip route del %s" % x),
            [x for x in response.splitlines() if 'default via' in x]))
        # self.tga['tgsess'].execute("ifdown eth1")
        # self.tga['tgsess'].execute("ifdown eth2")
        # self.tga['tgsess'].execute("ifup eth1")
        # self.tga['tgsess'].execute("ifup eth2")

        self.tga['tgsess'].execute(("ip addr del " + lab_credentials.get('ip_1326') + "/24 dev eth1"))
        self.tga['tgsess'].execute("ip link set eth1 up")
        self.tga['tgsess'].execute(("ip addr del " + lab_credentials.get('ip_1335') + "/24 dev eth2"))
        self.tga['tgsess'].execute("ip link set eth2 up")

        self.tga['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_1327') + " dev eth1"))
        self.tga['tgsess'].execute(("ip route del " + lab_credentials.get('ip_1333') + " via %s dev eth1") % self.wanIPs[0])
        self.tga['tgsess'].execute(("ip route add " + lab_credentials.get('ip_1331') + "/24 via %s dev eth1") % self.tb_para['ecva-lan0-ip'])
        self.tga['tgsess'].execute(("ip route del " + lab_credentials.get('ip_1340') + " via %s dev eth2") % self.wanIPs[1])
        self.tga['tgsess'].execute(("ip route add " + lab_credentials.get('ip_1338') + "/24 via %s dev eth2") % self.tb_para['ecva-lan1-ip'])
        self.step.genInfo(self.tga['tgsess'].execute("ip route"))

    def rebootSP(self, sphandle):
        self.spsessions[0] = sphandle
        self.spsessions[0].execute('config t')
        self.spsessions[0].execute('write mem')
        time.sleep(2)
        self.spsessions[0].execute('reboot')
        self.step.genInfo(" Waiting SP1 rebooting .... ")
        time.sleep(240)
        self.spsessions[0].close()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        #out2 = self.spsessions[0].execute('show version')
        #self.step.genInfo(out2)
        #return self.spsessions[0]

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            rmWanemDelay(self.wanemsessions[0])
            rmWanemDelay(self.wanemsessions[1])
            closeWanemCliSession(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[1])
            self.abortSendTraffics()
            self.restoreTgNetwork()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            time.sleep(15)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            if self.reboot_required:
                self.spsessions[0] = self.rebootSP(self.spsessions[0])
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
