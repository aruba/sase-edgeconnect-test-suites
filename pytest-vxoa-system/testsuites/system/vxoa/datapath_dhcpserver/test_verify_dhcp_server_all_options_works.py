import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpserver,
    pytest.mark.TestVerifyDhcpAllOptionsWorks,
    pytest.mark.skip()
]
class TestVerifyDhcpAllOptionsWorks(SystemVxoaDhcpServerTemp, TestCase):
    """
    vxoa-3603:Verify dhcp server all options works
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

    def test_VerifyDhcpAllOptionsWorks(self):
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
        results_sp = {}
        results_tg = {}
        num_passed = 0
        for i in range(len(optionNum)):
            num = optionNum[i]
            option_name = optionName[i]
            option_value = optionValue[i]

            if '^' in option_value:
                option_value = option_value.replace('^', ',')
            if '~' in option_value:
                option_value = option_value.replace('~', ' ')

            self.step.genInfo("Start testing option num: %s, name: %s, value: %s" % (num, option_name, option_value))
            if option_value == (lab_credentials.get('ip_0455') + " " + lab_credentials.get('ip_0579')):
                self.step.genInfo((lab_credentials.get('ip_0455') + " " + lab_credentials.get('ip_0579')))
            self.__editLinuxDhclientConfigFile(self.tgs[0]["tgsess"], option_name)
            self.__optionRestPoster(json_data, num, option_value)
            self.__restartLinuxInterface(self.tgs[0]["tgsess"])
            #self.__restartDhclient(self.tgs[0]["tgsess"])

            ret = self.__spsShellReadFile(self.spsessions[0], option_name, option_value)
            if ret:
                self.step.genInfo("Check result on sp: passed")
                results_sp[option_name] = "Pass"
            else:
                self.step.genInfo("Check result on sp: failed")
                results_sp[option_name] = "Fail"
            ret = self.__readDhcpLeasesFile(self.tgs[0]["tgsess"], option_name, option_value)
            if ret:
                self.step.genInfo("Check result on tg: passed")
                results_tg[option_name] = "Pass"
                num_passed = num_passed + 1
            else:
                self.step.genInfo("Check result on tg: failed")
                results_tg[option_name] = "Fail"

            if "mtu" in option_name:
                self.tgs[0]["tgsess"].execute("ifconfig eth1 mtu 1500")

        self.step.genInfo("====================sp result========================")
        self.step.genInfo(str(results_sp))
        self.step.genInfo("====================tg result========================")
        self.step.genInfo(str(results_tg))
        self.step.genInfo("============================================")

        assert_true(num_passed == len(optionNum))

        self.tgs[0]["tgsess"].execute("rm -f /etc/dhclient.conf")

        self.orig_deploymentjson = self.deploymentjson_init
        self.orig_interfacecontent = self.interfacecontent_init

    def __editLinuxDhclientConfigFile(self, session, option_name):
        dhclient_content = "interface \"%s\" { \rrequest %s;\r}"%(self.interfaceName, option_name)
        session.execute("echo '%s' > /etc/dhclient.conf" % dhclient_content)

    def __optionRestPoster(self, json_data, num, option_value):
        if json_data["modeIfs"][self.lanInterfaceNO]["applianceIPs"][0]["dhcpd"]["server"] is not None:
            json_data["modeIfs"][self.lanInterfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["options"] = {}
            json_data["modeIfs"][self.lanInterfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["options"][num] = option_value

        ret = appliancePost(RestURL.DEPLOYMENT, json_data)
        self.step.genInfo(ret)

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
