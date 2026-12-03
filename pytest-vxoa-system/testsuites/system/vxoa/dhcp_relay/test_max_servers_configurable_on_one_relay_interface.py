import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.test_max_servers_configurable_on_one_relay_interface
]
class TestOnehundredDhcpRelayTGB(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_37:Verify the max number of Servers configurable on one DHCP Relay interface
    author: zdai
    """
    def init(self):
        self.interfaceNO = 0
        self.dhcpserver = [self.tgb_eth1]  #self.wm1_eth1
        self.tgInterface = 1
        self.dhcprelay = self.spsessions[0]
        self.dhcprelayip = self.sp1lan0
        self.dhcpclient = self.tgs[0]
        self.wanemnxthop = [self.sp1wan0, "eth1"]
        self.howmuch = 20  #not include default
        self.vlanbegin = int(re.split(r'\.', self.sp1lan0)[1])+1  # 13
        self.severvlan = True
        # self.relayvlan = True
        # self.clientvlan = False

    def configDHCPserveronwanem2(self, configFromIp="", configRouter="", wanemsession="", wanemnetw="", endIp=100,
                                 configvlan=False, vlanNetwork=12, vlannum=3):
        # self.step.genStep("Setup DHCP server on  and start dhcpd service.")
        i = 0
        straaa = ""
        vlanlist = []

        if configvlan == True:
            while i < vlannum:
                configFromIp = configFromIp.replace(".%s." % re.split(r'\.', configFromIp)[1],
                                                    ".%s." % str(vlanNetwork))
                vlanrelayip = configFromIp.replace("%s.%s" % (re.split(r'\.', configFromIp)[2], re.split(r'\.',configFromIp)[3]),
                                                   "%s.%s" % (re.split(r'\.', configFromIp)[2], str(10)))
                vlanwithzero = configFromIp.replace("%s.%s" % (re.split(r'\.', configFromIp)[2], re.split(r'\.', configFromIp)[3]),
                                                    "%s.%s" % (re.split(r'\.', configFromIp)[2], str(0)))
                vlanlist.append(vlanwithzero)
                # self.step.genInfo("New ip:%s" % configFromIp)
                # self.step.genInfo("New ip network list:%s" % vlanlist)
                # Add route on wanem
                self.wanemsession.execute("ip route add %s/24 via %s dev %s" % (vlanwithzero, self.wanemnxthop[0], self.wanemnxthop[1]))
                dhcpConfiguration = self.getDhcpConfigurationFromIp(ip=configFromIp, endIp=endIp, router=vlanrelayip)
                ccc = [
                    "subnet %s netmask %s {\nrange %s %s;\noption subnet-mask %s;\noption broadcast-address %s;\noption routers %s;\noption domain-name-servers %s;\noption ntp-servers %s;\ndefault-lease-time %s;\nmax-lease-time %s;\n}\n"
                    % (dhcpConfiguration['dhcp_subnet'], dhcpConfiguration['dhcp_netmask'],
                       dhcpConfiguration['dhcp_range_from'], dhcpConfiguration['dhcp_range_to'],
                       dhcpConfiguration['dhcp_subnet_mask'], dhcpConfiguration['dhcp_boardcast'],
                       self.dhcprelayip, dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                       self.lease_time, self.lease_time)]
                #self.step.genInfo("ccc:%s" % ccc)
                straaa = straaa + str(ccc[0])
                if vlannum > 25:
                    time.sleep(1)
                i = i + 1
                vlanNetwork = vlanNetwork + 1

        configure_content = (
                "ddns-update-style interim;\n"
                "ignore client-updates;\n"
                "%s"
                "subnet %s.0 netmask %s {\n"
                "}\n"
                % (straaa, '.'.join(re.split(r'\.', wanemnetw)[0:3]), dhcpConfiguration['dhcp_netmask']
                   )
        )
        # self.step.genInfo("Config server1:%s" % configure_content)

        wanemsession.execute("mv -f /etc/dhcpd.conf /etc/dhcpd.conf.bak")
        wanemsession.execute("echo '%s' > /etc/dhcpd.conf" % configure_content)
        wanemsession.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)
        wanemsession.execute("service dhcpd start")  # restart

    def test_max_servers_configurable_on_one_relay_interface(self):
        self.systemVxoaDhcpRelayTemp1()

    def after(self):
        self.step.genStep("Verify the flows on ECVA and on ECVB and ECVD")
        # Verify that DHCP requests are classified as "BOOTP-DHCP" in the flows
        # with dhcp messages traversing through SP tunnels and as passthrough tunnel traffic
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        self.verifyFlow1(self.ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], self.ipresult[0], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.step.genStep(
            "Verify that the DHCP flows does not affect the CPU usage or trigger memory leak on the appliance")
        self.verifyCPUusageAndmemoryleak(spsession=self.spsessions[0])

    def serverAdd(self):
        for i in range(6):
            if self.checkServerStatus(self.dhcpserver[0]):
                break
            else:
                self.configServer()
                assert_true(i < 5)

        self.dhcpserver = [self.wm1_eth1]  # self.wm1_eth1
        self.configServer()
        for i in range(6):
            if self.checkServerStatus(self.dhcpserver[0]):
                break
            else:
                self.configServer()
                assert_true(i < 5)

        self.howmuch = 20
        self.dhcpserver = [self.tgb_eth1, self.wm1_eth1, (lab_credentials.get('ip_1197')), (lab_credentials.get('ip_1199')), (lab_credentials.get('ip_1201')), (lab_credentials.get('ip_1189')),
                           (lab_credentials.get('ip_1198')), (lab_credentials.get('ip_1195')), (lab_credentials.get('ip_1200')), (lab_credentials.get('ip_1193')), (lab_credentials.get('ip_1208')), (lab_credentials.get('ip_1204')),
                           (lab_credentials.get('ip_1214')), (lab_credentials.get('ip_1210')), (lab_credentials.get('ip_1216')), (lab_credentials.get('ip_1215')), (lab_credentials.get('ip_1217')), (lab_credentials.get('ip_1212')),
                           (lab_credentials.get('ip_1203')), (lab_credentials.get('ip_1203'))]  # 20 server at one relay

    def clientAdd(self):
        # Verify that DHCP Relay generates Self-Gen DHCP Discover messages to all the DHCP Servers configured and IP address assignment is successful based on shortest distance to Server and first offer received.
        self.dhcpserver = [self.wm1_eth1]