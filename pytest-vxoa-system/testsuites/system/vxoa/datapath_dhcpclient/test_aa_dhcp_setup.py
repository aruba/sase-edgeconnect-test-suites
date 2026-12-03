import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_sanity_dhcp,
    pytest.mark.datapath_dhcpclient,
    pytest.mark.datapath_dhcpclient_setup
]
class TestDhcpClientSetup(FlowsHelpers, DhcpHelpers, TestCase):
    """
    vxoa-3199:Set up: Configure dhcp client for appliances
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.wanemsession0 = createWanemCliSession(0)
        self.wanemsession1 = createWanemCliSession(1)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 20 seconds.")
        time.sleep(20)

    def test_DhcpClientSetup(self):
        self.step.genStep("Configure lables for interfaces in Deployment page on both appliances.")
        wan_labels = self.gmsrest.getWANLabels()
        lan_labels = self.gmsrest.getLANLabels()
        self.gmsrest.pushLabels()
        self.restoreInterfaces(self.spsessions, self.sps)

        deleteTunnel(self.spsessions)
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]}, "useBackupOnBrownout": False,
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],"backup": [wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Apply this overlay to both appliances, wait for a few seconds for overlay settings ready.")
        time.sleep(10)
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        
        self.step.genStep("Enable option 'Automatically include local subnets'.")
        #map(lambda x: x.execute("system auto-subnet add-local-lan enable"), self.spsessions)
        #map(lambda x: x.execute("system auto-subnet add-local-wan enable"), self.spsessions)
        self.__enableLocalSubnets('enable')

        dhcpConfiguration = self.getDhcpConfigurationFromIp(self.tb_para["SP1_APPIP"])
        self.step.genStep("Setup DHCP server on wanem and start dhcpd service.")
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

        self.wanemsession0.execute("mv -f /etc/dhcpd.conf /etc/dhcpd.conf.bak")
        self.wanemsession0.execute("echo '%s' > /etc/dhcpd.conf" % configure_content)
        self.wanemsession0.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)
        self.wanemsession0.execute("service dhcpd restart")

        #Add this line to keep ip route on wanem1 right
        self.wanemsession0.execute_async("service network restart")
        while True:
            res = self.wanemsession0.execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)

        self.step.genStep("Setup DHCP server on wanem2 and start dhcpd service.")
        dhcpConfiguration = self.getDhcpConfigurationFromIp(self.tb_para["SP3_APPIP"])
        configure_content =  (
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
        if "SP1_WAN1_VLAN0_DHCP_SUBNET" in list(self.tb_para.keys()):
            dhcpConfiguration = self.getDhcpConfigurationFromIp(self.tb_para["SP1_WAN1_VLAN0_DHCP_SUBNET"])
            configure_content = configure_content + (
            "\nsubnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"
            "}\n"
            %(dhcpConfiguration['dhcp_subnet'],dhcpConfiguration['dhcp_netmask'],dhcpConfiguration['dhcp_range_from'],dhcpConfiguration['dhcp_range_to'],
            dhcpConfiguration['dhcp_subnet_mask'],dhcpConfiguration['dhcp_boardcast'],dhcpConfiguration['dhcp_router'],
            dhcpConfiguration['dhcp_default_lease_time'],dhcpConfiguration['dhcp_max_lease_time'])
            )
        self.wanemsession1.execute("mv -f /etc/dhcpd.conf /etc/dhcpd.conf.bak")
        self.wanemsession1.execute("echo '%s' > /etc/dhcpd.conf" % configure_content)
        self.wanemsession1.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)
        self.wanemsession1.execute("service dhcpd restart")

    def tearDown(self):
        try:
            list(map(lambda x: x.close(), self.spsessions))
            closeWanemCliSession(self.wanemsession0)
            closeWanemCliSession(self.wanemsession1)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
