import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_dhcpv6_temp import SystemVxoaDHCPv6Temp
from api.common.tShark import *
#from templates.vxoa.vxoa_flowexport import FlowExport



pytestmark = [
    pytest.mark.system_test_vxoa_IPv6_TE,
    pytest.mark.test_04_TE_1328_IPv6_link_local_address_security_enhancement
]
class TestTE1328IPv6LinkLocalAddressSecurityEnhancement(SystemVxoaDHCPv6Temp,TestCase):
    """
    VXOA: TE1328-Changes required to drop packets ingress destined IPv6 link-local address for all applications other than
          ICMPv6 and VRRP packets.
    Description: IPv6 packets destined to link-local IP were by default punted to kernel. This was causing security
    hole by which miscreants could ssh, access ui and do wrong things. As interfaces with IPv6 link-local address are
    listening on port 22 (ssh), port 123 (ntp), port 443 (HTTP) applications, user/hacker can easily access the EC
    through ssh/http through the link-local address. As of now, EC does not have any mechanism to stop this access..
    Supported Version: <redacted-ip>/<redacted-ip>/<redacted-ip>/<redacted-ip>+
    author: Jkumar
    topology: TGA=====ecva
    steps:
        1. try to ssh to ecva lan0 using link local address.
        2. Config ecva has NTP server and verify the request/replay on ecva tcpdump.
        3. try connecting to 443 of ecva using link local address via telnet.
    """

    def setUp(self):
        self.init()
        self.tgs_name = self.drive_data['tgs']
        self.tgs = createSpecificTgInfos(self.tgs_name[0], 'full')

    def test_04_TE_1328_IPv6_link_local_address_security_enhancement(self):

        self.step.genStep("verify the ssh to link local will timeout")
        self.tgs[0]['tgsess'].execute("rm -rf  /root/.ssh/known_hosts")
        self.step.genInfo(("Executing ssh admin@" + lab_credentials.get('ip6_0949') + "%eth1"))
        response=self.tgs[0]['tgsess'].execute(("ssh admin@" + lab_credentials.get('ip6_0949') + "%eth1"), timeout=240)
        self.step.genInfo("RESPONSE:%s" % response)
        # time.sleep(240)
        assert_true("Connection timed out" in response)

      ####NTP test#####
        self.spsessions[0].execute("no ntp disable")
        self.spsessions[0].execute("no ntp server in.pool.ntp.org disable")
        self.spsessions[0].execute("ntp server in.pool.ntp.org version 4")
     # statis config ntp server as ecva on /etc/ntp.cong file
        #verify that ecva is set has NTp server on tga
        response = self.tgs[0]['tgsess'].execute("ntpq -p")
        assert_true(("fe80::20c:29ff:") in response)

        applianceCliToShell(self.spsessions[0])
        # self.spsessions[0].execute("tcpdump -i lan0")
        # NTPv4, Server, length 48
        self.step.genStep("Verify ecva will not respond to ntp client request by restating the ntpd service on tga.")
        self.spsessions[0].execute("nohup tcpdump -i lan0 > /tmp/tcpdump.log &")
        self.tgs[0]['tgsess'].execute("sudo systemctl restart ntpd")
        self.step.genInfo("Sleep 240 seconds.")
        self.tgs[0]['tgsess'].execute("sudo systemctl restart ntpd")
        time.sleep(420)
        self.spsessions[0].execute("killall -9 tcpdump")

        output = self.spsessions[0].execute("cat /tmp/tcpdump.log")
        assert_true(re.findall(r'NTPv4, Client, length 48', output))
        assert_false(re.findall(r'NTPv4, Server, length 48', output))

        self.step.genStep("verify the telnet to 443 will FAIL")
        response = self.tgs[0]['tgsess'].execute(("telnet " + lab_credentials.get('ip6_0949') + "%eth1 443"), timeout=180)
        assert_true("Connection timed out" in response)


    def tearDown(self):
        try:
            self.spsessions[0].execute("rm -rf /tmp/tcpdump.log")
            applianceShellToCli(self.spsessions[0])
            self.spsessions[0].execute("no ntp server in.pool.ntp.org version 4")
            self.spsessions[0].execute("ntp server in.pool.ntp.org disable")
            self.spsessions[0].execute("ntp disable")
            self.tgs[0]['tgsess'].execute("killall -9 tcpdump")

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
