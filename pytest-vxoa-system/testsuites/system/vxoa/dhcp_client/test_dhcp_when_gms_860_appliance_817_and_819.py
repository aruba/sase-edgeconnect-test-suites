import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.test_dhcp_when_gms_configured_with_817_upgraded_to_819,
    pytest.mark.skip()
]
class TestDhcpClientWhenGMSConfiguredWith817UpgradedTo819(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49896: Verify DHCP Client configuration & functionality with GMS 8.6.0 version provisioning 8.1.7 and 8.1.9 appliances
    author: Roxanne
    """
    def init(self):
        self.orig_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        self.final_version = '8.1.9'
        self.image = self.getReleaseImageVersion(self.final_version)
        self.test_version = '8.1.7'
        self.test_version_gms = '8.6.0'
        self.orig_version_gms = GmsTestGlobals.getGMSVersion()

    def test_dhcp_when_gms_configured_with_817_upgraded_to_819(self):
        if self.orig_version != self.test_version:
            self.step.genInfo('This test case only test %s' % self.test_version)
            sys.exit(0)
        # appliance B keep 8.1.7, appliance A upgrade to 8.1.9
        self.upgradeOneApplianceToHigherVersion()
        #self.checkCurrentGMSVersion()

        self.setupDHCPServer(self.wanemsessions[0], self.vxa_wan0, self.vxb_wan0)
        self.setupDHCPServer(self.wanemsessions[1], self.vxa_wan1, self.vxb_wan1)

        self.enableDHCPClientsFromGMS()

        for i in range(2):
            self.verifyDHCPClientProcessIsStarted(self.spsessions[i], 'wan0', isStarted=True)
            self.verifyDHCPClientProcessIsStarted(self.spsessions[i], 'wan1', isStarted=True)

        self.step.genStep("Verify IP allocation")
        self.dhcp_vxa_wan0_ip = self.verifyIPAllocation(self.spsessions[0], 'wan0', self.vxa_wan0)
        self.dhcp_vxa_wan1_ip = self.verifyIPAllocation(self.spsessions[0], 'wan1', self.vxa_wan1)
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        self.dhcp_vxb_wan1_ip = self.verifyIPAllocation(self.spsessions[1], 'wan1', self.vxb_wan1)

        self.configLabelsOnSP()
        self.createOverlay()

        self.step.genStep("Send flows from tga to tgb.")
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ['2401'], number=4)

        self.verifyFlow()

    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            self.step.genInfo('create_cmd are %s' % create_cmd)
            route_name_lan = [create_cmd[0].split()[2], create_cmd[1].split()[2]]
            route_name_wan = [create_cmd[2].split()[2], create_cmd[3].split()[2]]
            # rtr1-lan0, rtr2-lan1, rtr3-wan0, rtr4-wan1
            lan_ips = [create_cmd[0].split()[4], create_cmd[1].split()[4]]
            wan_ips = [create_cmd[2].split()[4], create_cmd[3].split()[4]]
            for j in range(2):
                sess.execute("system router %s ip %s label %s" % (
                    route_name_lan[j], lan_ips[j], self.lan_labels[self.drive_data['lan_labels'][1]]))
            # system router rtr3 dhcp vlan 0 label mpls
            sess.execute("system router %s dhcp vlan 0 label %s" % (
                    route_name_wan[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
            sess.execute("system router %s dhcp vlan 0 label %s" % (
                    route_name_wan[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
            sess.execute("shaper outbound wan max-bandwidth 50000")
            sess.execute("shaper inbound wan max-bandwidth 50000")

    def upgradeOneApplianceToHigherVersion(self):
        self.step.genStep("Check current appliance version")
        self.step.genStep("Install appliance A to version %s" % self.final_version)
        # latest_release_version = appliancehelper.getLatestImageVersion(self.test_version)
        latest_release_version = self.getReleaseImageVersion(self.final_version)
        self.installAppliance(latest_release_version, self.spsessions[0])

        self.__reboot_appliance()

        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.step.genStep("Verify appliance is installed correctly.")

        assert_equal(self.final_version, getApplianceVersion(self.spsessions[0], 'first_3d_str'))

    def __reboot_appliance(self):
        self.spsessions[0].execute('wr m')
        self.spsessions[0].execute('reboot')
        session.waitForAppliancesToReboot([self.spsessions[0]])
        time.sleep(50)

    def enableDHCPClientsFromGMS(self):
        self.step.genStep("Enable DHCP Clients on wan0 and wan1 from Orchestrator")
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne)
        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne)
        self.keep_a_deployment = copy.deepcopy(a_deployment)
        self.keep_b_deployment = copy.deepcopy(b_deployment)

        a_deployment['modeIfs'][2]["applianceIPs"][0]["ip"] = ""
        a_deployment['modeIfs'][2]["applianceIPs"][0]["mask"] = ""
        a_deployment['modeIfs'][2]["applianceIPs"][0]["wanNexthop"] = ""
        a_deployment['modeIfs'][2]["applianceIPs"][0]["dhcp"] = True

        a_deployment['modeIfs'][3]["applianceIPs"][0]["ip"] = ""
        a_deployment['modeIfs'][3]["applianceIPs"][0]["mask"] = ""
        a_deployment['modeIfs'][3]["applianceIPs"][0]["wanNexthop"] = ""
        a_deployment['modeIfs'][3]["applianceIPs"][0]["dhcp"] = True

        b_deployment['modeIfs'][2]["applianceIPs"][0]["ip"] = ""
        b_deployment['modeIfs'][2]["applianceIPs"][0]["mask"] = ""
        b_deployment['modeIfs'][2]["applianceIPs"][0]["wanNexthop"] = ""
        b_deployment['modeIfs'][2]["applianceIPs"][0]["dhcp"] = True

        b_deployment['modeIfs'][3]["applianceIPs"][0]["ip"] = ""
        b_deployment['modeIfs'][3]["applianceIPs"][0]["mask"] = ""
        b_deployment['modeIfs'][3]["applianceIPs"][0]["wanNexthop"] = ""
        b_deployment['modeIfs'][3]["applianceIPs"][0]["dhcp"] = True

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne, a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne, b_deployment)

        time.sleep(60)

    def setupDHCPServer(self, sess, ip_addr1, ip_addr2):
        self.step.genStep("Setup DHCP server and start dhcpd service.")
        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip_addr1, startIp=30, endIp=100, dns=(lab_credentials.get('ip_0385')),
                                                            ntp=(lab_credentials.get('ip_0527')))
        prefix1 = re.findall(r'.*\.', ip_addr1)[0]
        subnet1 = '%s0' % prefix1
        range1_from = '%s10' % prefix1
        range1_to = '%s11' % prefix1
        broadcast_address1 = '%s255' % prefix1
        router1 = '%s1' % prefix1

        prefix2 = re.findall(r'.*\.', ip_addr2)[0]
        subnet2 = '%s0' % prefix2
        range2_from = '%s10' % prefix2
        range2_to = '%s11' % prefix2
        broadcast_address2 = '%s255' % prefix2
        router2 = '%s1' % prefix2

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

                % (
                    subnet1, dhcpConfiguration['dhcp_netmask'],
                    range1_from, range1_to, dhcpConfiguration['dhcp_subnet_mask'],
                    broadcast_address1, router1,
                    dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                    dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time'],

                    subnet2, dhcpConfiguration['dhcp_netmask'],
                    range2_from, range2_to, dhcpConfiguration['dhcp_subnet_mask'],
                    broadcast_address2, router2,
                    dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                    dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time']

                )
        )

        sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        sess.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)

        self.step.genInfo(configure_content)
        sess.execute("service dhcpd restart")

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            self.restoreInterfaces(self.spsessions, self.sps)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.stopDHCPServer(self.wanemsessions[0])
            self.stopDHCPServer(self.wanemsessions[1])
            self.removeMGMTRouteOnAppliance()
            clearAllTgInfos(self.tgs)
            # reboot system next
            self.current = getApplianceVersion(self.spsessions[0], 'first_3d_str')
            if self.current != self.orig_version:
                self.spsessions[0].execute('boot system next')
                self.spsessions[0].execute("wr m")
                self.spsessions[0].execute("reboot")
                session.waitForAppliancesToReboot([self.spsessions[0]])
                time.sleep(50)
            self.spsessions[0].close()
            list(map(lambda x: x.close(), self.wanemsessions))
            self.cur_version_gms = GmsTestGlobals.getGMSVersion()
            #if self.cur_version_gms != self.orig_version_gms:
             #   self.upgradeToSpecifiedGMSVersion(self.orig_version_gms)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


