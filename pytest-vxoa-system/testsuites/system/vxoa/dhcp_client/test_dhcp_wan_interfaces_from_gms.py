import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy
pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.dhcp_client_compact_reg,
    pytest.mark.test_dhcp_wan_interfaces_from_gms
]
class TestDhcpClientWanInterfaceConfiguredFromGMS(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49879:Creation of DHCP Client on the appliance WAN interfaces & verification from Orchestrator
    author: Roxanne
    """

    def init(self):
        pass

    def test_dhcp_wan_interfaces_from_gms(self):
        self.setupDHCPServer(self.wanemsessions[0], self.vxb_wan0)
        self.setupDHCPServer(self.wanemsessions[1], self.vxb_wan1)
        self.step.genStep("Enable DHCP Clients on wan0 and wan1 from Orchestrator")
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne)
        keep_deployment = copy.deepcopy(b_deployment)
        b_deployment['modeIfs'][2]["applianceIPs"][0]["ip"] = ""
        b_deployment['modeIfs'][2]["applianceIPs"][0]["mask"] = ""
        b_deployment['modeIfs'][2]["applianceIPs"][0]["wanNexthop"] = ""
        b_deployment['modeIfs'][2]["applianceIPs"][0]["dhcp"] = True

        b_deployment['modeIfs'][3]["applianceIPs"][0]["ip"] = ""
        b_deployment['modeIfs'][3]["applianceIPs"][0]["mask"] = ""
        b_deployment['modeIfs'][3]["applianceIPs"][0]["wanNexthop"] = ""
        b_deployment['modeIfs'][3]["applianceIPs"][0]["dhcp"] = True

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne, b_deployment)

        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan0', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan1', isStarted=True)

        #reboot appliance from gms
        self.__reboot_appliance()

        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan0', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan1', isStarted=True)

        self.step.genStep("Disable DHCP Client")
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne, keep_deployment)

        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan0', isStarted=False)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan1', isStarted=False)

        self.step.genStep("Enable DHCP Client again")
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne, b_deployment)

        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan0', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan1', isStarted=True)

    def __reboot_appliance(self):
        self.spsessions[1].execute('wr m')
        self.spsessions[1].execute('reboot')
        session.waitForAppliancesToReboot([self.spsessions[1]])
        time.sleep(50)
        self.spsessions[1] = ApplianceSession(self.sps[1])

    def setupDHCPServer(self, sess, ip_addr1):
        self.step.genStep("Setup DHCP server and start dhcpd service.")
        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip_addr1, startIp=30, endIp=100, dns=(lab_credentials.get('ip_0385')),
                                                            ntp=(lab_credentials.get('ip_0527')))
        prefix1 = re.findall(r'.*\.', ip_addr1)[0]
        subnet1 = '%s0' % prefix1
        range1_from = '%s10' % prefix1
        range1_to = '%s100' % prefix1
        broadcast_address1 = '%s255' % prefix1
        router1 = '%s1' % prefix1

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

                % (
                    subnet1, dhcpConfiguration['dhcp_netmask'],
                    range1_from, range1_to, dhcpConfiguration['dhcp_subnet_mask'],
                    broadcast_address1, router1,
                    dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                    dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time']
                )
        )

        sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        sess.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)

        self.step.genInfo(configure_content)
        sess.execute("service dhcpd restart")