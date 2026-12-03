import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpclient,
    pytest.mark.TestVerifyApplianceCouldReceiveIpForWan0FromDhcpOnTgInAnotherSide,
    pytest.mark.skip()
]
class TestVerifyApplianceCouldReceiveIpForWan0FromDhcpOnTgInAnotherSide(FlowsHelpers, DhcpHelpers, TestCase):
    """
    vxoa-3207:Verify appliacne could receive IP for wan0 from DHCP server on TG in another side.
    author: ytan
    Disabled: Refer to VXOA-22853
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsession0 = createWanemCliSession(0)
        self.wanemsession1 = createWanemCliSession(1)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgs = createAllTgInfos()
        self.overlayId = None

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def test_VerifyApplianceCouldReceiveIpForWan0FromDhcpOnTgInAnotherSide(self):
        self.step.genStep("Setup DHCP server on TG and start dhcpd service.")
        dhcpConfiguration = self.getDhcpConfigurationFromIp(self.tb_para["SP1_APPIP"])
        configure_content = (
            "ddns-update-style interim;\n"
            "ignore client-updates;\n"
            "subnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "option domain-name-servers %s;\n"
                "option ntp-servers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"
            "}\n"
            %(dhcpConfiguration['dhcp_subnet'],dhcpConfiguration['dhcp_netmask'],dhcpConfiguration['dhcp_range_from'],dhcpConfiguration['dhcp_range_to'],
            dhcpConfiguration['dhcp_subnet_mask'],dhcpConfiguration['dhcp_boardcast'],dhcpConfiguration['dhcp_router'],dhcpConfiguration['dhcp_dns'],dhcpConfiguration['dhcp_ntp'],
            dhcpConfiguration['dhcp_default_lease_time'],dhcpConfiguration['dhcp_max_lease_time'])
        )

        dhcpConfiguration = self.getDhcpConfigurationFromIp(self.tb_para["SP3_APPIP"])
        configure_content = configure_content + (
            "\nsubnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "option domain-name-servers %s;\n"
                "option ntp-servers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"
            "}\n"
            %(dhcpConfiguration['dhcp_subnet'],dhcpConfiguration['dhcp_netmask'],dhcpConfiguration['dhcp_range_from'],dhcpConfiguration['dhcp_range_to'],
            dhcpConfiguration['dhcp_subnet_mask'],dhcpConfiguration['dhcp_boardcast'],dhcpConfiguration['dhcp_router'],dhcpConfiguration['dhcp_dns'],dhcpConfiguration['dhcp_ntp'],
            dhcpConfiguration['dhcp_default_lease_time'],dhcpConfiguration['dhcp_max_lease_time'])
        )

        dhcpConfiguration = self.getDhcpConfigurationFromIp(self.tb_para["TG2_DPIP"])
        configure_content = configure_content + (
            "\nsubnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "option domain-name-servers %s;\n"
                "option ntp-servers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"
            "}\n"
            %(dhcpConfiguration['dhcp_subnet'],dhcpConfiguration['dhcp_netmask'],dhcpConfiguration['dhcp_range_from'],dhcpConfiguration['dhcp_range_to'],
            dhcpConfiguration['dhcp_subnet_mask'],dhcpConfiguration['dhcp_boardcast'],dhcpConfiguration['dhcp_router'],dhcpConfiguration['dhcp_dns'],dhcpConfiguration['dhcp_ntp'],
            dhcpConfiguration['dhcp_default_lease_time'],dhcpConfiguration['dhcp_max_lease_time'])
        )

        dhcpConfiguration = self.getDhcpConfigurationFromIp(self.tb_para["TG4_DPIP"])
        configure_content = configure_content + (
            "\nsubnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "option domain-name-servers %s;\n"
                "option ntp-servers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"
            "}\n"
            %(dhcpConfiguration['dhcp_subnet'],dhcpConfiguration['dhcp_netmask'],dhcpConfiguration['dhcp_range_from'],dhcpConfiguration['dhcp_range_to'],
            dhcpConfiguration['dhcp_subnet_mask'],dhcpConfiguration['dhcp_boardcast'],dhcpConfiguration['dhcp_router'],dhcpConfiguration['dhcp_dns'],dhcpConfiguration['dhcp_ntp'],
            dhcpConfiguration['dhcp_default_lease_time'],dhcpConfiguration['dhcp_max_lease_time'])
        )

        self.tgs[1]['tgsess'].execute("mv -f /etc/dhcpd.conf /etc/dhcpd.conf.bak")
        self.tgs[1]['tgsess'].execute("echo '%s' > /etc/dhcpd.conf" % configure_content)
        self.tgs[1]['tgsess'].execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)
        self.tgs[1]['tgsess'].execute("service dhcpd restart")

        self.step.genStep("Configure dhcp relay agent on wanem.")
        # service dhcpd stop
        # echo 1 > /proc/sys/net/ipv4/conf/all/bootp_relay
        # echo 1 >/proc/sys/net/ipv4/ip_forward
        # modify /etc/sysconfig/dhcrelay
        # service dhcrelay start
        #'TG4_DPIP': '<redacted-ip>', 'TG2_DPIP': '<redacted-ip>'
        self.wanemsession0.execute("service dhcrelay stop")
        self.wanemsession0.execute("rm -f /var/run/dhcrelay.pid")
        self.wanemsession0.execute("service dhcpd stop")
        self.wanemsession0.execute("echo 1 > /proc/sys/net/ipv4/conf/all/bootp_relay")
        self.wanemsession0.execute("echo 1 >/proc/sys/net/ipv4/ip_forward")
        configure_content = (
            "INTERFACES=\"\"\n"
            "DHCPSERVERS=\"%s\"\n"
            %(self.tb_para['TG2_DPIP'])
        )
        self.wanemsession0.execute("echo '%s' > /etc/sysconfig/dhcrelay" % configure_content)
        self.wanemsession0.execute("service dhcrelay start")

        self.wanemsession1.execute("service dhcrelay stop")
        self.wanemsession1.execute("rm -f /var/run/dhcrelay.pid")
        self.step.genStep("Configure dhcp relay agent on wanem2.")
        self.wanemsession1.execute("service dhcpd stop")
        self.wanemsession1.execute("echo 1 > /proc/sys/net/ipv4/conf/all/bootp_relay")
        self.wanemsession1.execute("echo 1 >/proc/sys/net/ipv4/ip_forward")
        configure_content = (
            "INTERFACES=\"\"\n"
            "DHCPSERVERS=\"%s\"\n"
            %(self.tb_para['TG4_DPIP'])
        )
        self.wanemsession1.execute("echo '%s' > /etc/sysconfig/dhcrelay" % configure_content)
        self.wanemsession1.execute("service dhcrelay start")

        self.step.genStep("Configure dhcp client on spa. Remove applied overlay, Enable DHCP for wan0 and wan1 using CLI")
        self.gmsrest = GmsRest()
        if(len(list(self.gmsrest.getApplyOverlays().keys()))>0):
            self.overlayId=list(self.gmsrest.getApplyOverlays().keys())[0]
            self.step.genInfo("Save current overlayId:%s" % self.overlayId)
        else:
            self.step.genInfo("There is no apply overlay?")
        self.gmsrest.removeApplyOverlay()
        time.sleep(20)

        self.step.genStep("Disable option 'Automatically include local subnets' on both appliances.")
        #map(lambda x: x.execute('system auto-subnet add-local disable'), self.spsessions)
        self.__enableLocalSubnets(status="disable")

        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan1')
        time.sleep(60)

        self.step.genStep("Verify both wan0 and wan1 could receive IPs via DHCP.")
        response = self.spsessions[0].execute("show interfaces wan0")
        ip = re.findall("IP address.*?([0-9.]+)", response)[0]
        self.step.genInfo("Get dhcp assigned ip address for wan0: " + ip)

        response = self.spsessions[0].execute("show interfaces wan1")
        ip = re.findall("IP address.*?([0-9.]+)", response)[0]
        self.step.genInfo("Get dhcp assigned ip address for wan1: " + ip)

        self.step.genStep("Restore")
        # Restore static IP for wan interfaces
        # Stop dhcrelay service on wanem
        # Stop dhcpd service on wanem
        # Stop dhcpd service on tgb
        # Restore in tearDown

    def tearDown(self):
        try:
            self.wanemsession0.execute("service dhcrelay stop")
            #after dhcrelay service stopped, it didn't remove file of pid, it causes next loop running.
            self.wanemsession0.execute("rm -f /var/run/dhcrelay.pid")
            self.wanemsession1.execute("service dhcrelay stop")
            self.wanemsession1.execute("rm -f /var/run/dhcrelay.pid")
            self.tgs[1]['tgsess'].execute("service dhcpd stop")
            self.wanemsession0.execute("service dhcpd start")
            self.wanemsession1.execute("service dhcpd start")
            self.tgs[1]['tgsess'].execute("mv -f /etc/dhcpd.conf.bak /etc/dhcpd.conf")
            clearAllTgInfos(self.tgs)
            if self.overlayId is not None:
                self.gmsrest.addApplyOverlays(overlayid=self.overlayId)
            self.restoreInterfaces(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
            closeWanemCliSession(self.wanemsession0)
            closeWanemCliSession(self.wanemsession1)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
