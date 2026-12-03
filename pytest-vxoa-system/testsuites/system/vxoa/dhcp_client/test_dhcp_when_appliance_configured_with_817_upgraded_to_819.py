import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.test_dhcp_when_appliance_configured_with_817_upgraded_to_819,
    pytest.mark.skip()
]
class TestDhcpClientWhenApplianceConfiguredWith817UpgradedTo819(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49895:Verify DHCP Client functionality when appliance configured with version 8.1.7 is upgraded to <redacted-ip>
    author: Roxanne
    """
    def init(self):
        self.orig_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        self.final_version = '8.1.9'
        self.image = self.getReleaseImageVersion(self.final_version)
        self.test_version = '8.1.7'

    def test_dhcp_when_appliance_configured_with_817_upgraded_to_819(self):
        if self.orig_version != self.test_version:
            self.step.genInfo('This test case only test %s upgrade to  %s' % (self.test_version, self.final_version))
            sys.exit(0)
        self.configVlanSubInterfaces()
        self.setupDHCPServer(self.wanemsessions[0], self.vxa_wan0, self.vxa_wan0_vlan, self.vxb_wan0,
                             self.vxb_wan0_vlan)
        self.step.genStep(
            "Enable DHCP for wan0 and wan0.120, and configure security mode: %s. on vxa" % self.security_text)
        self.enableDHCPWithSecurityMode(self.spsessions[0], self.sps[0], 'wan0', 120, self.security_mode)

        self.step.genStep(
            "Enable DHCP for wan0 and wan0.10, and configure security mode: %s. on vxb" % self.security_text)
        self.enableDHCPWithSecurityMode(self.spsessions[1], self.sps[1], 'wan0', 10, self.security_mode)

        time.sleep(60)

        self.verifyDHCPClientProcessIsStarted(self.spsessions[0], 'wan0', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[0], 'wan0.120', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan0', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan0.10', isStarted=True)

        self.step.genStep("Verify IP allocation")
        self.dhcp_vxa_wan0_ip = self.verifyIPAllocation(self.spsessions[0], 'wan0', self.vxa_wan0)
        self.dhcp_vxa_wan0_vlan_ip = self.verifyIPAllocation(self.spsessions[0], 'wan0.120', self.vxa_wan0_vlan)
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        self.dhcp_vxb_wan0_vlan_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0.10', self.vxb_wan0_vlan)

        self.installImage()
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("Verify IP allocation")
        self.dhcp_vxa_wan0_ip = self.verifyIPAllocation(self.spsessions[0], 'wan0', self.vxa_wan0)
        self.dhcp_vxa_wan0_vlan_ip = self.verifyIPAllocation(self.spsessions[0], 'wan0.120', self.vxa_wan0_vlan)
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        self.dhcp_vxb_wan0_vlan_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0.10', self.vxb_wan0_vlan)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            self.restoreInterfaces(self.spsessions, self.sps)
            self.stopDHCPServer(self.wanemsessions[0])
            self.stopDHCPServer(self.wanemsessions[1])
            self.removeMGMTRouteOnAppliance()
            # reboot system next
            self.current = getApplianceVersion(self.spsessions[0], 'first_3d_str')
            if self.current != self.orig_version:
                list(map(lambda x: x.execute('boot system next'), self.spsessions))
                list(map(lambda x: x.execute('wr m'), self.spsessions))
                list(map(lambda x: x.execute('reboot'), self.spsessions))
                session.waitForAppliancesToReboot([self.spsessions[0]])
                session.waitForAppliancesToReboot([self.spsessions[1]])
                time.sleep(50)
            list(map(lambda x: x.close(), self.spsessions))
            list(map(lambda x: x.close(), self.wanemsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


