import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpserver,
    pytest.mark.TestVerifyDhcpNoOptionsOfClientNotCrash
]
class TestVerifyDhcpNoOptionsOfClientNotCrash(SystemVxoaDhcpServerTemp, TestCase):
    """
    VXOA-28492: Verify dhcp server has no option which configured on dhcp client that dhcp server will not crash
    author: ytan
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.gw = ""
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 36000
        self.deploymentjson_init = None
        self.interfacecontent_init = None

    def test_VerifyDhcpNoOptionsOfClientNotCrash(self):
        #Store the data
        json_data =  applianceGet(RestURL.DEPLOYMENT)
        self.deploymentjson_init = copy.deepcopy(json_data)
        self.interfacecontent_init = self.tgs[0]['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-%s"%self.interfaceName).splitlines()
        self.defaultRoute = self.getDefaultRoute()

        #if this file exist and sp didn't configure related option,, interface will get no ip.
        self.tgs[0]["tgsess"].execute("rm -f /etc/dhclient.conf")

        response =  self.tgs[0]["tgsess"].execute("ip route | grep 'dev eth0'")
        gateway = re.findall(r'via ([0-9.]+) dev eth0', response)[0]
        response = self.tgs[0]["tgsess"].execute("who")
        ips = re.findall(r'\(([0-9.]+)\)', response)
        for ip in list(set(ips)):
            response = self.tgs[0]["tgsess"].execute("ip route add %s/32 via %s" % (ip, gateway))
            self.step.genInfo("Add route for %s" % ip)

        #Set dhcp server first
        self.systemVxoaDhcpServerTemp()

        #Configure options one by one
        optionNum = []
        optionName = []
        optionValue = []
        for i in range(20):
            if "optionNum%02d" % i in list(self.drive_data.data.keys()):
                [x for x in self.drive_data["optionNum%02d" % i] if optionNum.append(x)]
                [x for x in self.drive_data["optionName%02d" % i] if optionName.append(x)]
                [x for x in self.drive_data["optionValue%02d" % i] if optionValue.append(x)]

        json_data = applianceGet(RestURL.DEPLOYMENT)
        applianceCliToShell(self.spsessions[0])

        i = random.randint(0, len(optionNum))
        self.step.genInfo("Try to test option %s" % optionName[i])

        num = optionNum[i]
        option_name = optionName[i]
        option_value = optionValue[i]

        if '^' in option_value:
            option_value = option_value.replace('^', ',')
        if '~' in option_value:
            option_value = option_value.replace('~', ' ')

        self.step.genInfo("Start testing option num: %s, name: %s, value: %s" % (num, option_name, option_value))
        self.__editLinuxDhclientConfigFile(self.tgs[0]["tgsess"], option_name)
        self.__restartLinuxInterface(self.tgs[0]["tgsess"])
        #self.__restartDhclient(self.tgs[0]["tgsess"])
        applianceShellToCli(self.spsessions[0])
        self.spsessions[0].execute("no cli session paging enable")
        output = self.spsessions[0].execute("show log matching error")
        self.step.genInfo(output)

        ret = self.__readDhcpLeasesFile(self.tgs[0]["tgsess"], option_name, option_value)
        if ret:
            self.step.genInfo("Check result on tg: passed")
        else:
            self.step.genInfo("Check result on tg: failed")

        if "mtu" in option_name:
            self.tgs[0]["tgsess"].execute("ifconfig eth1 mtu 1500")


        self.tgs[0]["tgsess"].execute("rm -f /etc/dhclient.conf")

        self.orig_deploymentjson = self.deploymentjson_init
        self.orig_interfacecontent = self.interfacecontent_init

    def __editLinuxDhclientConfigFile(self, session, option_name):
        dhclient_content = "interface \"%s\" { \rrequest %s;\r}"%(self.interfaceName, option_name)
        session.execute("echo '%s' > /etc/dhclient.conf" % dhclient_content)

    def __restartLinuxInterface(self, session):
        leasefile = "/var/lib/dhclient/dhclient-%s.leases" % self.interfaceName
        session.execute("rm -f %s" % leasefile)
        session.execute("ifdown %s" % self.interfaceName)
        res = session.execute_async("ifup %s" % self.interfaceName)
        while True:
            res = session.execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)

    def __restartDhclient(self, session):
        leasefile = "/var/lib/dhclient/dhclient-%s.leases" % self.interfaceName
        session.execute("rm -f %s" % leasefile)
        cmd = "dhclient %s -d -cf /etc/dhclient.conf" % self.interfaceName
        res = session.execute_async(cmd)
        while True:
            res = session.execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)

    def __spsShellReadFile(self, spsession, option_name, option_value):
        dhcpContent = spsession.execute("cat /etc/dhcpd.conf")
        lines = dhcpContent.splitlines()
        for line in lines:
            if option_name in line and option_value in line:
                return True
        return False

    def __readDhcpLeasesFile(self, session, option_name, option_value):
        leaseContent = session.execute("cat /var/lib/dhclient/dhclient-%s.leases" % self.interfaceName)
        lines = leaseContent.splitlines()
        for line in lines:
            if option_name in "policy-filter" and option_name in line:
                valutlist = option_value.split()
                for item in valutlist:
                    if not item in line:
                        return False
                return True

            if option_name in line and option_value in line.replace("\"", ""):
                return True
        return False
