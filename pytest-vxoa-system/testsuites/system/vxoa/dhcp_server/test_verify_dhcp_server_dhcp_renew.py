import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_dhcp_renew,
    pytest.mark.skip()
]
class TestVerifyDhcpServerDHCPRenew(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-49997: Verification of DHCP process when "DHCP RENEW" message is received by the DHCP Server
    author: lyang
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.tgInterface = 1
        self.gw = ""
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 60
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.ntpd = []
        self.lanVlanId = 0
        self.reboot_required = False
        self.skip_errors = True
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        if self.tb_para['PORTAL_ACCOUNT'] == "PVX100systest3":
            self.vmInst = VmWareTools(self.drive_data['vm_host'][0], self.drive_data['vm_port'][0],
                                  self.drive_data['vm_user'][0], self.drive_data['vm_pwd'][0])
            vm_name =self.drive_data['vm_name'][0]
        elif self.tb_para['PORTAL_ACCOUNT'] == "PVX100systest9":
            self.vmInst = VmWareTools(self.drive_data['vm_host_systest9'][0], self.drive_data['vm_port'][0],
                                      self.drive_data['vm_user'][0], self.drive_data['vm_pwd'][0])
            vm_name =self.drive_data['vm_name_systest9'][0]

    def test_verify_dhcp_server_dhcp_renew(self):
        # save init configuration before every changes
        self.orig_interfacecontent = self.tgs[0]['tgsess'].execute(
            "cat /etc/sysconfig/network-scripts/ifcfg-%s" % self.interfaceName).splitlines()
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        self.before()
        sys_info = getSystemInfo(self.spsessions[0])
        self.step.genStep(
            "Configure %s as DHCP server on web deployment page:" % self.lanInterfaceName)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease)

        self.step.genStep("Modify configuration file of %s interface on tga which is connected to %s of appliance:" % (
        self.interfaceName, self.lanInterfaceName))
        self.enableDHCPInterface(tg=self.tgs[0], interfaceNO=self.interfaceNO)

        self.step.genStep("Restart network on tga:")
        self.restartInterface(tg=self.tgs[0], interfaceName=self.interfaceName)
        self.step.genStep("Check if %s got an ip address." % self.interfaceName)
        self.acquired_ip = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)
        self.step.genInfo("Acquired IP: %s" % self.acquired_ip)
        assert_true(self.acquired_ip != "")
        self.verifyDHCPRenewPackage(sps=self.spsessions[0],sessioninterface=self.lanInterfaceName)
        self.after()

    def restoreTgNetwork(self, tg, defaultRoute, orig_interfacecontent, interfaceNO, interfaceName):
        self.step.genInfo("Restore configuration for tg.")
        list(map(lambda x: tg['tgsess'].execute("ip route add %s" % x), defaultRoute))
        tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % (
        "\r".join(orig_interfacecontent), interfaceNO))
        self.restartInterface(tg, interfaceName)

    def verifyDHCPRenewPackage(self, sps, sessioninterface):
        self.step.genStep("Verify DHCP Server functionality: Renew")
        self.step.genInfo("Renew request after expiry of 50% of the lease period")
        dhcp_lease = self.getDhcpLeaseByIp(self.acquired_ip)
        lease_time_starts = dhcp_lease['starts']
        applianceCliToShell(sps)
        sps.execute("tcpdump -i %s -w ~/dump.log -s 0 udp and port 67 and port 68 &" % sessioninterface)
        self.step.genInfo("Waiting for %s seconds" % self.lease)
        time.sleep(6*60)
        sps.execute("killall tcpdump")
        messResult = sps.execute("tcpdump -r ~/dump.log -vvv")
        self.step.genInfo(messResult)
        applianceShellToCli(sps)
        assert_true("DHCP:REQUEST" in messResult or "Request" in messResult)
        assert_true("ACK" in messResult)
        dhcp_lease_renew = self.getDhcpLeaseByIp(self.acquired_ip)
        lease_time_renew_starts = dhcp_lease_renew['starts']
        # renew with in lease end time, lease starts should be updated
        self.step.genInfo("Lease time starts: %s, should be updated and less than renew lease time:%s" %(lease_time_starts,lease_time_renew_starts))
        assert_true(lease_time_renew_starts > lease_time_starts)

        # renew after lease end time
        self.step.genInfo("Renew request after expiry of the lease timer")
        self.vmInst.vSphereLogin()
        self.vmInst.update_virtual_nic_state(vm_name=vm_name, nic_number=3, new_nic_state='disconnect')
        self.step.genStep("Disconnect vSphere host.")
        self.vmInst.disconnectHost()
        applianceCliToShell(sps)
        sps.execute("tcpdump -i %s -w ~/dump.log -s 0 udp and port 67 and port 68 &" % sessioninterface)
        self.step.genInfo("Waiting for lease time expired")
        time.sleep(self.lease+20)
        self.vmInst.vSphereLogin()
        self.vmInst.update_virtual_nic_state(vm_name=self.drive_data['vm_name'][0], nic_number=3, new_nic_state='connect')
        self.step.genStep("Disconnect vSphere host.")
        self.vmInst.disconnectHost()
        self.step.genInfo("Waiting for %s seconds" % self.lease)
        time.sleep(self.lease)
        sps.execute("killall tcpdump")
        renewMessage = sps.execute("tcpdump -r ~/dump.log -vvv")
        self.verifyDhcpServerMessage(renewMessage, is_renew=True)

        self.acquired_ip = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)
        self.step.genInfo("Acquired IP: %s" % self.acquired_ip)
        assert_true(self.acquired_ip != "")

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genStep("Restore NIC State to connect.")
            self.vmInst.vSphereLogin()
            self.vmInst.update_virtual_nic_state(vm_name=self.drive_data['vm_name'][0], nic_number=3, new_nic_state='connect')
            self.step.genStep("Disconnect vSphere host.")
            self.vmInst.disconnectHost()
            self.step.genInfo("Restore TG network configuration.")
            self.restoreTgNetwork(self.tgs[0], self.defaultRoute, self.orig_interfacecontent,self.interfaceNO,self.interfaceName)
            self.step.genInfo("Restore deployment for appliance.")
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


