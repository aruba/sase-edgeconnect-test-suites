import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from api.common.apmgm_dependency import *
import copy
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

# Template class for DHCP server with ISC 4
class SystemVxoaDhcpServerISC4Temp(SystemVxoaVRFTemp,FlowsHelpers, DhcpHelpers, TestCase):
    """
    Steps of this template:
    1. Configure dhcp server on appliance
    2.
    author: lyang
    date: 2019-06-25
    """

    # Overload the 'init' method to initialize variable
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.lanVlan0Id = ''
        self.gw = ""
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.ntpd = []
        self.mac = self.getMacAddress(self.interfaceName)
        self.configDHCPViaOrch = False
        self.rangeStart = 100
        self.rangeEnd = 200
        self.lease = 3600
        self.deploymentjson_init = None
        self.interfacecontent_init = None
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

    # Overlay the 'before' method to do some pre-setup
    def before(self):
        pass

    # Overload the 'configTgNetwork' method to configure network settings on TG
    def configTgNetwork(self):
        pass

    # Overload the 'configTgNetwork' method to restore network settings on TG
    def restoreTgNetwork(self):
        pass

    # Overload the 'after' method to exeucte steps after testing
    def after(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.orig_deploymentjson = None
        self.orig_interfacecontent = None
        self.lanVlanId = 0
        self.reboot_required = False
        self.host = []
        self.staticIp = []
        self.staticMac = []
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")
        self.beyond819 = compareApplianceVersion(self.spsessions[0], "8.1.9")
        self.beyond820 = compareApplianceVersion(self.spsessions[0], '8.2.0')
        self.beyond830 = compareApplianceVersion(self.spsessions[0], '8.3.0')
        self.beyond9010 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0387')))
        self.beyond934 = compareApplianceVersion(self.spsessions[0], '9.3.4')
        self.beyond9500 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0439')))

        # Default Parameters Definition
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.lanVlan0Id = ''
        self.gw = ""
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.ntpd = []
        self.mac = ""
        self.configDHCPViaOrch = False
        self.rangeStart = 100
        self.rangeEnd = 200
        self.lease = 3600
        self.tgInterface =1
        self.deploymentjson_init = None
        self.interfacecontent_init = None
        self.max_bw = applianceGet(RestURL.DEPLOYMENT)['sysConfig']['maxBW']

        self.init()
        #self.mac = self.getMacAddress(self.interfaceName)
        self.defaultRoute = self.getDefaultRoute()
        self.lan_interface = self.drive_data['lan_interface']
        self.dhclient_lease_file = ["/var/lib/dhclient/dhclient--eth1.lease", "/var/lib/dhclient/dhclient-eth1.leases"]


        if self.beyond9010:
            self.__enableSubnetSharingAndAddLocal()
            self.init()
            self.vrf_init()
            self.enable_vrf()
            self.add_segments(self.all_segments)
            self.enableSubnetSharing_vrf(sps=self.sps)
            self.seg_id=self.get_segment_id(segment="Red")
            self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
            self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)



    def Update_vrf_deployment(self,session,interface,vrf,vrf_zone_id=None):

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, session)
        if vrf_zone_id==None:
            vrf_zone = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
            zone_id=vrf_zone[str(vrf)]["0"]["id"]
        else:
            zone_id=vrf_zone_id
        for i in json_data["modeIfs"]:
            if i["ifName"]==interface:
                logger.info(i["applianceIPs"][0]["vrf"])
                for j in i["applianceIPs"]:
                    j["vrf"]=vrf
                    j["zone"] = zone_id
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, session)


    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))


    def systemVxoaDhcpServerIcs4Temp(self):
        # save init configuration before every changes
        self.orig_interfacecontent = self.tgs[0]['tgsess'].execute(
            "cat /etc/sysconfig/network-scripts/ifcfg-%s" % self.interfaceName).splitlines()
        self.step.genInfo(self.orig_interfacecontent)
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        # remove /etc/dhclient.conf file that will impact client gets ip address
        self.tgs[0]['tgsess'].execute("rm -f /etc/dhclient.conf")

        self.before()

        # Configure network on TG if necessary
        self.configTgNetwork()

        sys_info = getSystemInfo(self.spsessions[0])
        self.step.genStep(
            "Configure %s as DHCP server on web deployment page or with CLI commands:" % self.lanInterfaceName)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease)
        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        self.spsessions[0].execute("echo '' > /var/opt/tms/dhcpd/dhcpd.leases")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)
        if self.reboot_required:
            self.step.genStep("Reboot appliance.")
            self.spsessions[0].execute("write memory")
            self.spsessions[0].execute("reboot")
            assert_true(session.waitForAppliancesToReboot([self.spsessions[0]]))
            self.spsessions[0].close()

            self.step.genInfo("Sleep 30 seconds.")
            time.sleep(30)
            self.spsessions[0] = ApplianceSession(self.sps[0])
            self.step.genStep("Verify that DHCP Server process is started")
            applianceCliToShell(self.spsessions[0])
            ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
            self.spsessions[0].execute("echo '' > /var/opt/tms/dhcpd/dhcpd.leases")
            applianceShellToCli(self.spsessions[0])
            assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)

        self.step.genStep("Modify configuration file of %s interface on tga which is connected to %s of appliance:" % (
        self.interfaceName, self.lanInterfaceName))
        self.enableDHCPInterface(tg=self.tgs[0], interfaceNO=self.interfaceNO)

        self.step.genStep("Restart network on tga:")
        if self.lanVlanId != 0:
            self.__restartInterface(tg=self.tgs[0], interfaceName="%s.%d" % (self.interfaceName, self.lanVlanId))
            self.step.genStep("Check if %s.%d got an ip address." % (self.interfaceName, self.lanVlanId))
            assert_true(
                self.getInterfaceIP(tg=self.tgs[0], interfaceName="%s.%d" % (self.interfaceName, self.lanVlanId)) != "")
        else:
            self.__restartInterface(tg=self.tgs[0], interfaceName=self.interfaceName)
            self.step.genStep("Check if %s got an ip address." % self.interfaceName)
            assert_true(self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName) != "")

        self.after()

    def get_tg_config(self, tg, interface):
        tgConfig = []
        tg['tgsess'].execute("clear")
        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % interface)
        for line in ifcfg_eth_content.splitlines():
            if "HWADDR=" in line.upper():
                line = re.findall(r'HWADDR=(.*)', line)
                tgConfig.append(line)
        return tgConfig

    def setupDHCPServer(self, json_data=None, interfaceNO=0, gw="", lanIp=(lab_credentials.get('ip_0846')), rangeStart=30, rangeEnd=40,
                        lease=10, lanVlanId=0, dns=[], ntpd=[]):
        """
        Configure dhcp server on lan interface
        :param json_data: Json data of deployment
        :param interfaceNO: 0: lan0, 1:lan1
        :param gw:
        :param lanIp: ip of lan
        :param rangeStart: dhcp ip range start
        :param rangeEnd: dhcp ip range end
        :param lease: lease time in minutes
        :return:
        """
        if lanVlanId != 0:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["vlan"] = str(lanVlanId)

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["type"] = "server"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"] = []
        if self.dns:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = self.dns
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
        if self.ntpd:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ntpd"] = self.ntpd
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ntpd"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbios"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbiosNodeType"] = "B"

        if len(self.host) > 0:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["host"] = {}
            for i in range(len(self.host)):
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["host"][self.host[i]] = {
                    "mac": self.staticMac[i], "ip": self.staticIp[i]}
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["host"] = {}

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["dhcpserver"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82"] = False
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82_policy"] = "append"

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["prefix"] = '.'.join(
            re.split(r'\.', lanIp)[0:3]) + ".0/24"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = '.'.join(
            re.split(r'\.', lanIp)[0:3]) + "." + str(rangeStart)
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = '.'.join(
            re.split(r'\.', lanIp)[0:3]) + "." + str(rangeEnd)

        if len(json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"]) == 0:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"].append("")

        if gw != "":
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"][0] = gw
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"][0] = lanIp

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["maxLease"] = lease
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["defaultLease"] = lease

        self.step.genInfo(json_data)
        validate = appliancePost(RestURL.DEPLOYMENT_VALIDATE, json_data)
        self.step.genInfo("%s" % validate)
        assert_true(not validate['err'])
        ret = appliancePost(RestURL.DEPLOYMENT, json_data)
        self.step.genInfo(ret)
        if self.beyond9010:
            self.seg_id=self.get_segment_id(segment="Red")
            self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
            self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)


    def restoreDHCPConfiguration(self, configvlan=False, vlansp=""):
        self.step.genStep("Set dhcp relay on appliances to none.")
        for x in range(4):
            json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[x])
            flag = False
            #self.step.genInfo(json_data)

            for i in range(2):
                self.subinterfaceNO = 0
                if "dhcpd" in list(json_data["modeIfs"][i]["applianceIPs"][self.subinterfaceNO].keys()):
                    json_data["modeIfs"][i]["applianceIPs"][self.subinterfaceNO]["dhcpd"]["type"] = "none"
                flag = True

            if configvlan and vlansp == self.sps[x]:
                self.step.genInfo("Restore relay on vlan")
                subinterfaceNO = 0
                while subinterfaceNO < self.howmuch:
                    # Just for lan0
                    subinterfaceNO += 1
                    if "dhcpd" in list(json_data["modeIfs"][0]["applianceIPs"][subinterfaceNO].keys()):
                        json_data["modeIfs"][0]["applianceIPs"][subinterfaceNO]["dhcpd"]["type"] = "none"
                    flag = True

            if flag:
                ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[x])
                self.step.genInfo(ret)

    def getDhcpClientLeases(self, tg, dhclient_lease_file=[]):
        self.step.genStep("Verify lease file content")
        response = None
        if len(dhclient_lease_file) == 0:
            return response
        for i in range(10):
            self.step.genInfo("Loop %s" % i)
            for lease_file in dhclient_lease_file:
                file_exist = tg['tgsess'].execute("locate %s" % lease_file)
                if file_exist:
                    response = tg['tgsess'].execute("cat %s" % lease_file)
                    self.step.genInfo("%s" % response)
                    break
                self.step.genInfo("Lease file not found")
            if response is not None:
                break
            time.sleep(2)
        return response

    def verifyDhcpConfig(self, sps):
        self.step.genStep("Verify DHCP configuration on Appliance")
        response = applianceGet(RestURL.DHCP_LEASES)

    def verifyDHCPRequestPackage(self, session, tg, interfaceNO, sessioninterface):
        self.step.genStep("Verify DHCP Server functionality: Discover,Offer,Request,Ack")
        applianceCliToShell(session)
        session.execute("killall tcpdump")
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap udp and port 67 and port 68 &" % sessioninterface)
        tg_config = self.get_tg_config(tg=tg, interface=interfaceNO)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('./dhtest -m %s -i eth%s -V -T 300' % (str(tg_config[0][0]), self.tgInterface))
        # ./dhtest -m 00:0C:29:0E:21:49 -i eth1 -V -T 300
        response = tg['tgsess'].execute(
            './dhtest -m %s -i eth%s -V' % (str(tg_config[0][0]), self.tgInterface))
        tg['tgsess'].execute('killall dhtest')
        time.sleep(5)
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        self.verifyDhcpServerMessage(messResult)
        self.verifyDhcpClientMessages(response)
        self.acquired_ip = re.findall(r'Acquired IP: (.*)', response)[0].strip()
        self.verifyDhcpLeaseState(acuired_ip=self.acquired_ip, state='active')

    def verifyDHCPReleasePackage(self, session, tg, interfaceNO, sessioninterface):
        self.step.genStep("Verify DHCP release functionality")
        applianceCliToShell(session)
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("tcpdump -i %s -s 0 -w ~/222target.cap udp and port 67 and port 68 &" % sessioninterface)
        tg_config = self.get_tg_config(tg=tg, interface=interfaceNO)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('./dhtest -m %s -i eth%s -V -r -T 300' % (str(tg_config[0][0]), self.tgInterface))
        # ./dhtest -m 00:0C:29:0E:21:49 -i eth1 -V -r
        response = tg['tgsess'].execute(
            './dhtest -m %s -i eth%s -V -r -T 300' % (str(tg_config[0][0]), self.tgInterface))
        tg['tgsess'].execute('killall dhtest')
        time.sleep(5)
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 222target.cap -vvv")
        applianceShellToCli(session)
        if self.beyond934:
            self.step.genStep("Not verifying DHCP release functionality as only active IPs will show up Appliance UI as per defect VXOA-73011")
        else:
            self.verifyDhcpLeaseState(acuired_ip=self.acquired_ip, state='free')

    def verifyDhcpLeaseState(self, acuired_ip, state, loop=30):
        for i in range(loop):
            dhcp_lease = self.getDhcpLeaseByIp(acuired_ip)
            if len(dhcp_lease) == 0:
                time.sleep(1)
            elif "state" in dhcp_lease:
                if dhcp_lease['state'] != state:
                    time.sleep(1)
                else:
                    break
            else:
                break
        assert_true(dhcp_lease['state'] == state)

    def verifyDhcpLeaseTime(self, acuired_ip, lease_time):
        dhcp_lease = self.getDhcpLeaseByIp(acuired_ip)
        lease_starts = dhcp_lease['starts']
        lease_ends = dhcp_lease['ends']
        assert_true(lease_time == (lease_ends - lease_starts))

    def verifyDhcpClientMessages(self, message):
        acquired_ip = re.findall(r'Acquired IP: (.*)', message)[0].strip()
        assert_true(acquired_ip != "")

    def verifyDhcpServerMessage(self, message, is_renew=False):
        if not is_renew:
            assert_true("DISCOVER" in message or "Discover" in message)
            assert_true("OFFER" in message or "Offer" in message)
        assert_true("REQUEST" in message or "Request" in message)
        assert_true("ACK" in message)

    def getDhcpLeaseByIp(self, leaseIpAddress=''):
        self.step.genStep("Get DHCP Lease by IP %s on Appliance via rest api" % leaseIpAddress)
        assert_true(leaseIpAddress != '')
        dhcp_lease = {}
        for i in range(30):
            rest = applianceGet(RestURL.DHCP_LEASES)
            self.step.genInfo("DHCP Lease Rest Data: %s" % rest)
            if leaseIpAddress in rest:
                dhcp_lease = rest[leaseIpAddress]
                break
            else:
                time.sleep(1)
        return dhcp_lease

    def configDHCPclient(self, tg, interfaceNO=1):
        self.step.genStep("Configure tg %s eth%s with dhcp enable" % (tg['name'], interfaceNO))
        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % interfaceNO)
        self.step.genInfo("Enable dhcp on interface!")
        self.step.genInfo(ifcfg_eth_content)
        ifcfg_eth_content_new = []
        for line in ifcfg_eth_content.splitlines():
            if "TYPE=" in line.upper() or "DEVICE=" in line.upper() or "HWADDR=" in line.upper() or "ONBOOT" in line.upper():
                ifcfg_eth_content_new.append(line)
        ifcfg_eth_content_new.append("BOOTPROTO=dhcp")
        ifcfg_eth_content_new.append("NAME=eth1")
        tg['tgsess'].execute(
            "echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%s" % ("\r".join(ifcfg_eth_content_new), interfaceNO))
        tg['tgsess'].execute("ifdown eth%s" % interfaceNO)
        tg['tgsess'].execute("ifup eth%s" % interfaceNO)

    def __enableDHCPServer(self, json_data=None, interfaceNO=0):
        """
        Enable dhcp server on lan interface, you should configure it before call this function
        :param json_data: Json data of deployment
        :param interfaceNO: 0: lan0, 1:lan1
        :return:
        """
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["type"] = "server"
        ret = appliancePost(RestURL.DEPLOYMENT, json_data)
        self.step.genInfo(ret)

    def __disableDHCPServer(self, json_data=None, interfaceNO=0):
        """
        Disable dhcp server on lan interface
        :param json_data: Json data of deployment
        :param interfaceNO: 0: lan0, 1:lan1
        :return:
        """
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["type"] = "none"
        ret = appliancePost(RestURL.DEPLOYMENT, json_data)
        self.step.genInfo(ret)

    def enableDHCPInterface(self, tg=None, interfaceNO=1):
        """
        Modify interface to enable dhcp client
        :param tg: tg connection
        :param interfaceNO: 1: eth1, 2: eth2
        :return:
        """
        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%d" % interfaceNO)
        self.step.genInfo("Enable dhcp on interface!")
        self.step.genInfo(ifcfg_eth_content)
        ifcfg_eth_content_new = []
        for line in ifcfg_eth_content.splitlines():
            if "TYPE=" in line.upper() or "DEVICE=" in line.upper() or "HWADDR=" in line.upper() or "ONBOOT" in line.upper():
                if self.lanVlanId != 0 and "DEVICE=" in line.upper():
                    ifcfg_eth_content_new.append("%s.%d" % (line.strip(), self.lanVlanId))
                else:
                    ifcfg_eth_content_new.append(line)
        ifcfg_eth_content_new.append("BOOTPROTO=dhcp")
        ifcfg_eth_content_new.append("NAME=eth1")
        if self.lanVlanId != 0:
            ifcfg_eth_content_new.append("VLAN=yes")
            tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d.%d" % (
            "\r".join(ifcfg_eth_content_new), interfaceNO, self.lanVlanId))
        else:
            tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % (
            "\r".join(ifcfg_eth_content_new), interfaceNO))

    def enableStaticInterface(self, tg=None, interfaceNO=1, ip=(lab_credentials.get('ip_0848')), mac=""):
        """
        Modify interface to use static ip configuration
        :param tg: tg connection
        :param interfaceNO: 1: eth1, 2: eth2
        :param ip: static ip address
        :return:
        """
        ifcfg_eth_content_new = []
        ifcfg_eth_content_new.append("TYPE=Ethernet")
        ifcfg_eth_content_new.append("DEVICE=%s" % self.interfaceName)
        ifcfg_eth_content_new.append("HWADDR=%s" % mac)
        ifcfg_eth_content_new.append("BOOTPROTO=none")
        ifcfg_eth_content_new.append(("NETMASK=255.255.255.0"))
        ifcfg_eth_content_new.append("IPADDR=%s" % ip)
        ifcfg_eth_content_new.append("ONBOOT=yes")
        ifcfg_eth_content_new.append("USERCTL=no")
        ifcfg_eth_content_new.append("PEERDNS=yes")
        ifcfg_eth_content_new.append("IPV6INIT=no")
        tg['tgsess'].execute(
            "echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % ("\r".join(ifcfg_eth_content_new), interfaceNO))

    def __restartInterface(self, tg=None, interfaceName="eth1"):
        """
        Restart interface
        :param tg: tg connection
        :param interfaceName: eg. eth1/eth2
        :return:
        """
        res = ""
        if self.lanVlanId != 0:
            tg['tgsess'].execute("killall dhclient")
            res = tg['tgsess'].execute_async("ifup %s" % interfaceName)
        else:
            tg['tgsess'].execute("ifdown %s" % interfaceName)
            res = tg['tgsess'].execute_async("ifup %s" % interfaceName)
        while True:
            res = tg['tgsess'].execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)

    def restartInterface(self, tg=None, interfaceName="eth1"):
        """
        Restart interface
        :param tg: tg connection
        :param interfaceName: eg. eth1/eth2
        :return:
        """
        res = ""
        if self.lanVlanId != 0:
            tg['tgsess'].execute("killall dhclient")
            res = tg['tgsess'].execute_async("ifup %s" % interfaceName)
        else:
            tg['tgsess'].execute("ifdown %s" % interfaceName)
            res = tg['tgsess'].execute_async("ifup %s" % interfaceName)
        while True:
            res = tg['tgsess'].execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)

    def getInterfaceIP(self, tg=None, interfaceName="eth1"):
        """
        Get ip address of interface
        :param tg: tg connection
        :param interfaceName: eg, eth1/eth2
        :return: ip string
        """
        for i in range(5):
            ip_content = tg['tgsess'].execute("ifconfig %s" % interfaceName)
            ips = re.findall(r'([0-9]+.[0-9]+.[0-9]+.[0-9]+)', ip_content)
            self.step.genInfo(ip_content)
            for ip in ips:
                if "255" not in ip:
                    return ip
            time.sleep(5)
        return ""

    def getMacAddress(self, InterfaceName="eth1"):
        response = self.tgs[0]['tgsess'].execute("ifconfig %s" % InterfaceName)
        mac = re.findall(r'[HWaddr|ether] ([0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5})', response)[0]
        return mac.strip()

    def getDefaultRoute(self):
        response = self.tgs[0]['tgsess'].execute("ip route")
        defaultRoute = [x for x in response.splitlines() if 'default via' in x]
        return defaultRoute

    def verifyDhcpClientGetIpAddress(self, tg, interface_name, vlan, range_start, range_end, loop=20):
        for i in range(loop):
            self.step.genInfo("ip addr show %s.%d |grep 'inet ' | sed 's/^.*inet //g'|sed 's#/24.*$##g'" % (interface_name, vlan))
            tg_vlan_ip = tg["tgsess"].execute("ip addr show %s.%d |grep 'inet ' | sed 's/^.*inet //g'|sed 's#/24.*$##g'" % (interface_name, vlan))
            if tg_vlan_ip == '':
                time.sleep(3)
                continue
            else:
                break
        self.step.genInfo("tg_vlan_ip: %s" % tg_vlan_ip)
        assert_true(str(vlan) in str(tg_vlan_ip))
        assert_true(range_start <= int(tg_vlan_ip.split(".")[-1]) <= range_end)

    def verifyDhcpServer(self, sps):
        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(sps)
        ret = sps.execute(" ps -ef | grep dhcpd")
        applianceShellToCli(sps)
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases" in ret)

    def setTunnelBandwidth(self):
        for ap in ["yes", "no"]:
            json_data = applianceGet(RestURL.DEPLOYMENT, other_app=ap)
            self.step.genInfo(json_data)
            #Set wan0 and wan1 outbound to max bandwidth according to different appliance mode: router/bridge/server
            mod = json_data["sysConfig"]["mode"]
            for i,modeIfs in enumerate(json_data["modeIfs"]):
                ifName = modeIfs["ifName"].encode('raw_unicode_escape')
                if ifName=='wan0' or ifName=='wan1' or ifName=='bvi0' or ifName=='bvi1' or ifName=='mgmt0':
                    # bridge mode
                    if mod == 'bridge' and ifName == 'bvi0':
                        json_data["modeIfs"][i]["applianceIPs"][0]["brifs"]['wan0']["maxBW"]["outbound"] = self.max_bw
                    elif mod == 'bridge' and ifName == 'bvi1':
                        json_data["modeIfs"][i]["applianceIPs"][0]["brifs"]['wan1']["maxBW"]["outbound"] = self.max_bw
                    # inline router mode or server mode
                    else:
                        json_data["modeIfs"][i]["applianceIPs"][0]["maxBW"]["outbound"] = self.max_bw

            ret = appliancePost(RestURL.DEPLOYMENT, json_data, other_app=ap)
            self.step.genInfo("%s" % ret)

    def tearDown(self):
        try:
            if self.beyond9010:
                self.delete_segments()
                self.disable_vrf()
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            self.step.genInfo(self.orig_deploymentjson)
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            self.step.genInfo("%s" % ret)

            self.tgs[0]['tgsess'].execute('killall dhtest')

            self.after()
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

