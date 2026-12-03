import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpclient,
    pytest.mark.TestVerifyAutoTunnelWithIpFromDhcpNotBeCreatedWhenHardenEnabled,
    pytest.mark.skip()
]
class TestVerifyAutoTunnelWithIpFromDhcpNotBeCreatedWhenHardenEnabled(FlowsHelpers, DhcpHelpers, TestCase):
    """
     vxoa-3205:Verify auto-tunnel with IP from DHCP server couldn't be created when harden is enabled.
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.wansession = createWanemCliSession()

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.lan0_subnet = re.findall(r'.*\.', self.tb_para['SP1_LAN0'])[0] + '0'
        self.wan0_subnet = re.findall(r'.*\.', self.tb_para['SP1_APPIP'])[0] + '0'
        self.spa_wan0 = self.tb_para['SP1_APPIP']
        self.spb_wan0 = self.tb_para['SP2_APPIP']

    def test_VerifyAutoTunnelWithIpFromDhcpNotBeCreatedWhenHardenEnabled(self):
        self.step.genStep("Removed applied overlay.")
        self.gmsrest = GmsRest()
        self.overlayId=list(self.gmsrest.getApplyOverlays().keys())[0]
        self.gmsrest.removeApplyOverlay()

        self.step.genStep("Verify all tunnels are deleted.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=0)

        self.step.genStep("Enable DHCP and harden for wan0 using CLI.")
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')

        self.step.genStep("Verify wan0 could receive the IP.")
        time.sleep(60)
        response = self.spsessions[0].execute("show interfaces wan0")
        ip = re.findall("IP address.*?([0-9.]+)", response)[0]
        self.step.genInfo("Get dhcp assigned ip address: " + ip)
        self.__setHardenForInterface(self.spsessions[0], self.sps[0], "wan0")

        self.step.genStep("Enable auto-tunnel option using CLI.# system auto-tunnel enable")
        printCliError(self.spsessions[0].execute("system auto-tunnel enable"))
        printCliError(self.spsessions[1].execute("system auto-tunnel enable"))
        self.spsessions[0].execute("system auto-ipid enable")
        self.spsessions[1].execute("system auto-ipid enable")
        self.spsessions[0].execute("wr m")
        self.spsessions[1].execute("wr m")
        time.sleep(60)

        response = self.spsessions[0].execute("show interface wan0")
        self.wan0_dhcp_ip = re.findall(r'IP[v4]* address:\s+(\S+)', response)[0]
        self.step.genInfo("")
        assert_true(
            ipaddress.ip_address(str(self.wan0_dhcp_ip)) in ipaddress.ip_network(str(self.wan0_subnet + '/24')))
        self.wansession.execute("ip route del %s/24 via %s dev eth1" % (self.lan0_subnet, self.spa_wan0))
        self.wansession.execute("ip route add %s/24 via %s dev eth1" % (self.lan0_subnet, self.wan0_dhcp_ip))

        self.step.genStep("Send traffic from tga to tgb.")
        pinging(self.tgs[0], self.tgs[1])
        time.sleep(30)

        self.step.genStep("Verify no tunnel is created on spa side.Verify tunnel auto_tun_spbip_to_spaip is created but down.")
        response = self.spsessions[0].execute("show tunnel summary")
        count1 = response.count("Up - Active")
        count2 = response.count(("0.0.0.0"))
        count = count1 - count2
        assert_equal(count, 0)

        self.step.genStep("Stop the traffic and delete all tunnels.")
        pingAbort(self.tgs[0])
        deleteTunnel(self.spsessions)

        self.step.genStep("Disable harden for wan0 using CLI.")
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')
        time.sleep(10)

        self.step.genStep("Re-send the traffic.")
        pinging(self.tgs[0], self.tgs[1])
        time.sleep(30)

        self.step.genStep("Verify auto-tunnel is created and up.Verify traffic is optimized which means passing through the auto-tunnel.")
        response = self.spsessions[0].execute("show interfaces wan0")
        ip_spa = re.findall("IP address.*?([0-9.]+)", response)[0]
        response = self.spsessions[1].execute("show interfaces wan0")
        ip_spb = re.findall("IP address.*?([0-9.]+)", response)[0]
        self.tuns= ["auto_tun_%s_to_%s" % (ip_spa.strip(), ip_spb.strip()), "auto_tun_%s_to_%s" % (ip_spb.strip(), ip_spa.strip())]

        for i,other_app in enumerate(['no', 'yes']):
            assert_true(self.verifyTunnelUp(self.tuns[i], other_app=other_app))

        for i,other_app in enumerate(['no', 'yes']):
            assert_true(self.__verifyPingFlows(other_app=other_app, tunnel=self.tuns[i]))

        self.step.genStep("Stop the traffic.")
        pingAbort(self.tgs[0])

        self.step.genStep("Restore static IP for wan0 and re-applied the overlay to both appliances.Disable auto-tunnel on both appliances and ensure harden is disabled for wan0.")
        #Do it in tearDown

    def __setHardenForInterface(self, spsession, sp, interface):
        """
        get ip address and set harden on the appliance
        spsession: appliance session
        sp: appliance node info
        interface: wan0/wan1/etc...
        """
        response = spsession.execute("show interfaces %s" % interface)
        ip = re.findall("IP address.*?([0-9.]+)", response)[0]

        script = sp['init_script'].split('\r\n')
        create_cmd = [x for x in script if 'system router' in x and interface in x][0]
        name = create_cmd.split()[2]
        #run command: system router rtr3 ip <redacted-ip> harden

        sp_version = getApplianceVersion(spsession, ret="all")
        version = sp_version[:5]
        if version < "8.1.3":
            spsession.execute("system router %s dhcp vlan 0 harden" % name)
        else:
            spsession.execute("system router %s dhcp vlan 0 security-mode 1" % name)

        spsession.execute('write memory')

    def __verifyPingFlows(self, loops=10, interval=10, other_app='no', tunnel=""):
        # Verify if there is ping Flows in specified loops.
        # In every loop, print the current flows
        # Below variables should be defined in test case
        # self.other_app: 'no' - current appliance, 'yes' - another appliance
        for i in range(loops):
            self.flows = self.getFlows([3,27], other_app)
            self.step.genInfo("---------Loop %s: %s." % (i+1,self.flows))
            if ['icmp', tunnel] in self.flows:
                return True
            time.sleep(interval)
        return False

    def restoreIpRoute(self):
        self.step.genStep("Restore IP Route")
        self.wansession.execute("ip route del %s/24 via %s dev eth1" % (self.lan0_subnet, self.wan0_dhcp_ip))
        self.wansession.execute("ip route add %s/24 via %s dev eth1" % (self.lan0_subnet, self.spa_wan0))

    def tearDown(self):
        try:
            pingAbort(self.tgs[0])
            deleteTunnel(self.spsessions)
            self.restoreIpRoute()
            clearAllTgInfos(self.tgs)
            self.gmsrest.addApplyOverlays(overlayid=self.overlayId)
            self.restoreInterfaces(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
