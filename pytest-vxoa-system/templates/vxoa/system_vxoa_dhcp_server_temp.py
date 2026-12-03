import lab_credentials
from api.common.apmgm_dependency import *
import copy
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

class SystemVxoaDhcpServerTemp(SystemVxoaVRFTemp,object):
    """
    Steps of this template:
    1. Configure dhcp server on appliance
    2. Configure dhcp client on eth interface on tg
    3. Reboot network on tg
    4. Verify eth get ip address
    author: ytan
    """
    #Overload the 'init' method to initialize variable
    def init(self):
        pass

    #Overlay the 'before' method to do some pre-setup
    def before(self):
        pass
    
    #Overload the 'configTgNetwork' method to configure network settings on TG
    def configTgNetwork(self):
        pass
    
    #Overload the 'configTgNetwork' method to restore network settings on TG
    def restoreTgNetwork(self):
        pass
    
    #Overload the 'after' method to exeucte steps after testing
    def after(self):
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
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
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.gw = ""
        self.rangeStart = 100
        self.rangeEnd = 200
        self.lease = 60
        self.mac = ""
        self.ntpd = ""
        self.init()
        self.mac = self.getMacAddress(self.interfaceName)
        self.defaultRoute = self.getDefaultRoute()
        self.beyond9010 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0387')))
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


        
    def systemVxoaDhcpServerTemp(self):
        #save init configuration before every changes
        self.orig_interfacecontent = self.tgs[0]['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-%s"%self.interfaceName).splitlines()
        self.step.genInfo(self.orig_interfacecontent)
        json_data =  applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        #remove /etc/dhclient.conf file that will impact client gets ip address
        self.tgs[0]['tgsess'].execute("rm -f /etc/dhclient.conf")

        self.before()

        # Configure network on TG if necessary
        self.configTgNetwork()
        
        sys_info = getSystemInfo(self.spsessions[0])
        self.step.genStep("Configure %s as DHCP server on web deployment page or with CLI commands:" % self.lanInterfaceName)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw, lanIp=sys_info["IP Address (%s)"%self.lanInterfaceName].split("/")[0], rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease)
        if self.reboot_required:
            self.step.genStep("Reboot appliance.")
            self.spsessions[0].execute("write memory")
            self.spsessions[0].execute("reboot")
            session.waitForAppliancesToReboot([self.spsessions[0]])
            self.spsessions[0].close()

            self.step.genInfo("Sleep 30 seconds.")
            time.sleep(30)
            self.spsessions[0] = ApplianceSession(self.sps[0])

        self.step.genStep("Modify configuration file of %s interface on tga which is connected to %s of appliance:"%(self.interfaceName,self.lanInterfaceName))
        self.enableDHCPInterface(tg=self.tgs[0], interfaceNO=self.interfaceNO)

        self.step.genStep("Restart network on tga:")
        if self.lanVlanId != 0:
            self.__restartInterface(tg=self.tgs[0], interfaceName="%s.%d" % (self.interfaceName, self.lanVlanId))
            self.step.genStep("Check if %s.%d got an ip address." % (self.interfaceName, self.lanVlanId))
            assert_true(self.getInterfaceIP(tg=self.tgs[0], interfaceName="%s.%d" % (self.interfaceName, self.lanVlanId)) != "")
        else:
            self.__restartInterface(tg=self.tgs[0], interfaceName=self.interfaceName)
            self.step.genStep("Check if %s got an ip address." % self.interfaceName)
            assert_true(self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName) != "")

        self.after()

    def setupDHCPServer(self, json_data = None, interfaceNO=0, gw="", lanIp=(lab_credentials.get('ip_0846')), rangeStart=30, rangeEnd=40, lease=10):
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
        if self.lanVlanId != 0:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["vlan"] = str(self.lanVlanId)

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["type"] = "server"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"] = []

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ntpd"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbios"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbiosNodeType"] = "B"

        if len(self.host) > 0:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["host"]={}
            for i in range(len(self.host)):
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["host"][self.host[i]] = {"mac": self.staticMac[i], "ip" : self.staticIp[i]}
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["host"] = {}

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["dhcpserver"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82"] = False
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82_policy"] = "append"

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["prefix"] = '.'.join(re.split(r'\.',lanIp)[0:3]) + ".0/24"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = '.'.join(re.split(r'\.',lanIp)[0:3]) + "." + str(rangeStart)
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = '.'.join(re.split(r'\.',lanIp)[0:3]) + "." + str(rangeEnd)

        if len(json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"]) == 0:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"].append("")

        if gw != "":
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"][0] = gw
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"][0] = lanIp

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["maxLease"] = lease
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["defaultLease"] = lease

        self.step.genInfo(json_data)
        ret = appliancePost(RestURL.DEPLOYMENT, json_data)
        self.step.genInfo(ret)
        if self.beyond9010:
            self.seg_id=self.get_segment_id(segment="Red")
            self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
            self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)


    def __enableDHCPServer(self, json_data = None, interfaceNO=0):
        """
        Enable dhcp server on lan interface, you should configure it before call this function
        :param json_data: Json data of deployment
        :param interfaceNO: 0: lan0, 1:lan1
        :return:
        """
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["type"] = "server"
        ret = appliancePost(RestURL.DEPLOYMENT, json_data)
        self.step.genInfo(ret)

    def __disableDHCPServer(self, json_data = None, interfaceNO=0):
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
                    ifcfg_eth_content_new.append("%s.%d"%(line.strip(),self.lanVlanId))
                else:
                    ifcfg_eth_content_new.append(line)
        ifcfg_eth_content_new.append("BOOTPROTO=dhcp")
        if self.lanVlanId != 0:
            ifcfg_eth_content_new.append("VLAN=yes")
            tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d.%d" % ("\r".join(ifcfg_eth_content_new), interfaceNO, self.lanVlanId))
        else:
            tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % ("\r".join(ifcfg_eth_content_new), interfaceNO))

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
        tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % ("\r".join(ifcfg_eth_content_new), interfaceNO))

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

    def tearDown(self):
        try:
            if self.beyond9010:
                self.delete_segments()
                self.disable_vrf()
            self.step.genStep('Restore settings.')
            self.after()
            self.restoreTgNetwork()
            self.step.genInfo("Restore deployment for appliance.")
            self.step.genInfo(self.orig_deploymentjson)
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            self.step.genInfo("Restore configuration for tg.")
            if self.lanVlanId != 0:
                response = self.tgs[0]['tgsess'].execute("ip route")
                list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route del %s" % x), [y for y in response.splitlines() if 'default via' in y]))
                time.sleep(5)
                list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route add %s" % x), self.defaultRoute))
            else:
                response = self.tgs[0]['tgsess'].execute("ip route")
                list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route del %s" % x), [y for y in response.splitlines() if 'default via' in y]))
                static_ip = [self.tb_para["TG1_DPIP"], self.tb_para["TG3_DPIP"]]
                self.enableStaticInterface(tg=self.tgs[0], interfaceNO=self.interfaceNO, ip=static_ip[self.interfaceNO - 1],mac=self.mac)
                self.tgs[0]['tgsess'].execute("ifdown %s" % self.interfaceName)
                self.tgs[0]['tgsess'].execute("ifup %s" % self.interfaceName)
                list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route add %s" % x), self.defaultRoute))

            self.tgs[0]['tgsess'].execute_async("ifdown eth0; ifup eth0")
            while True:
                res = self.tgs[0]['tgsess'].execute_completed()
                if res: break;
                time.sleep(1)

            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)