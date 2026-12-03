import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from api.common.apmgm_dependency import *
import copy
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import ast
import re

# Template class for DHCP server with ISC 4
class SystemVxoaDhcpServerISC4NewTemp(SystemVxoaVRFTemp,FlowsHelpers, DhcpHelpers, TestCase):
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
        self.all_segments=self.drive_data['all_segments']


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
        self.beyond9010 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0387')))
        self.beyond9030 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0390')))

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
        self.dhcp_options = []
        self.options_check = False
        self.acquired_ip_list = []
        self.nepk = None

        self.init()
        #self.mac = self.getMacAddress(self.interfaceName)
        self.defaultRoute = self.getDefaultRoute()
        self.lan_interface = self.drive_data['lan_interface']
        self.dhclient_lease_file = ["/var/lib/dhclient/dhclient--eth1.lease", "/var/lib/dhclient/dhclient-eth1.leases"]

        self.init()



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
        self.orig_interfacecontent = self.tgs[1]['tgsess'].execute(
            "cat /etc/sysconfig/network-scripts/ifcfg-%s" % self.interfaceName).splitlines()
        self.step.genInfo(self.orig_interfacecontent)
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        # remove /etc/dhclient.conf file that will impact client gets ip address
        self.tgs[1]['tgsess'].execute("rm -f /etc/dhclient.conf")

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
        self.enableDHCPInterface(tg=self.tgs[1], interfaceNO=self.interfaceNO)

        self.step.genStep("Restart network on tga:")
        if self.lanVlanId != 0:
            self.__restartInterface(tg=self.tgs[1], interfaceName="%s.%d" % (self.interfaceName, self.lanVlanId))
            self.step.genStep("Check if %s.%d got an ip address." % (self.interfaceName, self.lanVlanId))
            assert_true(
                self.getInterfaceIP(tg=self.tgs[1], interfaceName="%s.%d" % (self.interfaceName, self.lanVlanId)) != "")
        else:
            self.__restartInterface(tg=self.tgs[1], interfaceName=self.interfaceName)
            self.step.genStep("Check if %s got an ip address." % self.interfaceName)
            assert_true(self.getInterfaceIP(tg=self.tgs[1], interfaceName=self.interfaceName) != "")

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
                        lease=10, lanVlanId=0, prefix=".0/24", dns=[], ntpd=[], ip_pool_range=[],expect_error = False,
                        static_ip = False, options=[], appliance_post=True, nepk=None):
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
        #logger.info(ip_pool_range)
        #logger.info(json_data)
        if ntpd is None:
            ntpd = []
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

        if len(self.host) > 0 and static_ip:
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

        if prefix == ".0/24":
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["prefix"] = '.'.join(
                re.split(r'\.', lanIp)[0:3]) + prefix
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["prefix"] = prefix

        if rangeStart != "":
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = '.'.join(
                re.split(r'\.', lanIp)[0:3]) + "." + str(rangeStart)
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = '.'.join(
                re.split(r'\.', lanIp)[0:3]) + "." + str(rangeEnd)
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = ""
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = ""

        if self.beyond9030:
            j = 0
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"] = {}
            for i in ip_pool_range:
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"][j] = {}
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"][j]["start"]  = '.'.join(
                    re.split(r'\.', lanIp)[0:3]) + "." + str(i[0])
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"][j]["end"] = '.'.join(
                    re.split(r'\.', lanIp)[0:3]) + "." + str(i[1])
                j = j+1

            if len(options) > 0:
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["options"] = {}
                for i in range(len(options)):
                    self.options_id = options[i][0]
                    self.options_value = options[i][3]
                    json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["options"][
                        self.options_id] = self.options_value
            else:
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["options"] = {}

        if len(json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"]) == 0:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"].append("")

        if gw != "":
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"][0] = gw
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"][0] = lanIp

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["maxLease"] = lease
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["defaultLease"] = lease

        if appliance_post:
            #self.step.genInfo(json_data)
            validate = appliancePost(RestURL.DEPLOYMENT_VALIDATE, json_data)
        else:
            #self.step.genInfo(json_data)
            validate = postGmsRestSession(GmsRestURL.DEPLOYMENT_VALIDATE_NEPK % nepk, json_data)
            self.step.genInfo("%s" % validate)
            assert_true(not validate['err'])

        self.step.genInfo("%s" % validate)
        if expect_error:
            if re.search(r"DHCP server must have at leaset one IP Pool",validate['err']):
                self.step.genInfo('Error Captured- Configure atleast one IP pool')
            elif re.search(r"DHCP server configuration Gateway IP .* is not in the same subnet as interface's IP", validate['err']):
                self.step.genInfo('Error Captured- Gateway IP is not same as interface IP')
            elif re.search(r"DHCP server configuration subnet prefix .* isn't in exact same subnet as interface's IP", validate['err']):
                self.step.genInfo('Error Captured- Configured subnet prefix is not matching with ip pool')
            elif re.search(r"DHCP server configuration must have subnet defined",validate['err']):
                self.step.genInfo('Error Captured- Configure subnet prefix')
            elif re.search(r"DHCP server configuration static host's .* IP address .* must be outside dynamic IP range ", validate['err']):
                self.step.genInfo('Error Captured- Static ip overlaps with DHCP pool')
        else:
            assert_true(not validate['err'])
            if appliance_post:
                ret = appliancePost(RestURL.DEPLOYMENT, json_data)
            else:
                ret = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk, json_data)
            self.step.genInfo(ret)
            if self.beyond9010:
                self.seg_id=self.get_segment_id(segment="Red")
                self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
                self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)



    def configureSubInterfaceFromAppliance(self, json_data=None, interface_name="lan0", num=4, vlanIdStart=20, ip_pool_range=[], options = [],subInterface_data = {}):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i in range(vlanIdStart, vlanIdStart + num):
                    vlan_ip = "10.8.%d.10" % i
                    vlan_id = str(i)
                    subInterface_data = {}
                    subInterface_data["ip"] = vlan_ip
                    subInterface_data["mask"] = 24
                    subInterface_data["vlan"] = vlan_id
                    subInterface_data["subif"] = None
                    subInterface_data["wanNexthop"] = ""
                    subInterface_data["wanSide"] = False if interface_name.startswith("lan") else True
                    subInterface_data["lanSide"] = False if interface_name.startswith("wan") else True
                    subInterface_data["dhcp"] = False
                    subInterface_data["harden"]= 0
                    subInterface_data["behindNAT"] = "none"
                    subInterface_data["label"] = ""
                    subInterface_data["maxBW"] = {}
                    subInterface_data["dhcpd"] = {}
                    subInterface_data["dhcpd"]["type"] = "server"
                    subInterface_data["dhcpd"]["server"] = {}
                    subInterface_data["dhcpd"]["server"]["prefix"] = "10.8.%d.0/24" % i
                    subInterface_data["dhcpd"]["server"]["ipStart"]= "10.8.%d.%s" % (i, self.rangeStart)
                    subInterface_data["dhcpd"]["server"]["ipEnd"]= "10.8.%d.%s" % (i, self.rangeEnd)
                    subInterface_data["dhcpd"]["server"]["ip_range"] = {}
                    x = 0
                    for ip in ip_pool_range:
                        subInterface_data["dhcpd"]["server"]["ip_range"][x] = {}
                        subInterface_data["dhcpd"]["server"]["ip_range"][x]["start"] = "10.8.%d.%s" % (i,str(ip[0]))
                        subInterface_data["dhcpd"]["server"]["ip_range"][x]["end"] = "10.8.%d.%s" % (i,str(ip[1]))
                        x = x + 1
                    subInterface_data["dhcpd"]["server"]["gw"]= ["10.8.%d.12" % i]
                    subInterface_data["dhcpd"]["server"]["dns"] = []
                    subInterface_data["dhcpd"]["server"]["ntpd"]= []
                    subInterface_data["dhcpd"]["server"]["netbios"]= []
                    subInterface_data["dhcpd"]["server"]["netbiosNodeType"]= "B"
                    subInterface_data["dhcpd"]["server"]["maxLease"] = "3600"
                    subInterface_data["dhcpd"]["server"]["defaultLease"] ="3600"
                    subInterface_data["dhcpd"]["server"]["options"] = {}
                    for j in range(len(options)):
                        self.options_id = options[j][0]
                        self.options_value = options[j][3]
                        subInterface_data["dhcpd"]["server"]["options"][self.options_id] = self.options_value
                    subInterface_data["dhcpd"]["server"]["host"] = {}
                    subInterface_data["dhcpd"]["server"]["mask"] = ""
                    subInterface_data["dhcpd"]["server"]["startOffset"]= ""
                    subInterface_data["dhcpd"]["server"]["endOffset"] = ""
                    subInterface_data["dhcpd"]["server"]["defGwEnable"] = False
                    subInterface_data["dhcpd"]["relay"] = {}
                    subInterface_data["dhcpd"]["relay"]["dhcpserver"] = []
                    subInterface_data["dhcpd"]["relay"]["option82"] = False
                    subInterface_data["dhcpd"]["relay"]["option82_policy"] = "append"
                    logger.info(subInterface_data)
                    mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo(json_data)
        ret = appliancePost(RestURL.DEPLOYMENT, json_data)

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

    def verifyDHCPRequestPackage(self, session, tg, interfaceNO, sessioninterface, no_of_clients = 1, mac = [], options=[], options_check=True, options_expect=[], renew= False, static_ip = False):
        self.step.genStep("Verify DHCP Server functionality: Discover,Offer,Request,Ack")
        applianceCliToShell(session)
        session.execute("killall tcpdump")
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap udp and port 67 and port 68 &" % sessioninterface)
        tg_config = self.get_tg_config(tg=tg, interface=interfaceNO)
        if mac == []:
            mac.append(tg_config[0][0])
            logger.info(mac)
            #mac = ast.literal_eval(mac)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        if no_of_clients > 1 and len(mac) <= 1:
            self.step.genInfo('./dhcp_clients.py -i eth%s -s %s' % (interfaceNO, self.no_of_clients))
            if options_check:
                response = tg['tgsess'].execute(
                    './dhcp_clients.py -i eth%s -s %s -o y' %(interfaceNO, self.no_of_clients))
            else:
                response = tg['tgsess'].execute(
                    './dhcp_clients.py -i eth%s -s %s' % (interfaceNO, self.no_of_clients))
        else:
            response = ''
            for s_mac in mac:
                self.step.genInfo('./dhtest -m %s -i eth%s -V -T 300' % (str(s_mac), interfaceNO))
                # ./dhtest -m 00:0C:29:0E:21:49 -i eth1 -V -T 300
                if options_check:
                    response += tg['tgsess'].execute(
                    './dhtest -m %s -i eth%s -V -T 300 -l 000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f202122232425262728292a2b2c2d2e2f303132333435363738393a3b3c3d3e3f404142434445464748494a4b4c4d4e4f505152535455565758595a5b5c5d5e5f60616263' % (
                        str(s_mac), interfaceNO))
                else:
                    response += tg['tgsess'].execute(
                        './dhtest -m %s -i eth%s -V' % (str(s_mac), interfaceNO))

        tg['tgsess'].execute('killall dhtest')
        time.sleep(5)
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        self.verifyDhcpServerMessage(response, is_renew = renew)
        if options_check:
            for line in messResult.splitlines():
                match = re.findall(r'Option ([0-9]+), length [0-9]+: (.*)', line)
                if match:
                    for i in range(len(options)):
                        if (options[i][0] == int(match[0][0])):
                            if (str(options_expect[i][3]) in str(match[0][1])):
                                #self.step.genInfo("Configured Option %s Value %s and Actual Option %s Value %s" % (options[i][0], options_expect[i][3], match[0][0], match[0][1]))
                                assert_true(str(options_expect[i][3]) in str(match[0][1]),"Options Configured and obtained are not Matching")
                            else:
                                if (int(options[i][0]) == 51):
                                    self.step.genInfo("Skip Option 51 as it changes over time")
                                else:
                                    self.step.genInfo("###########Configured Option %s Value %s NOT same as Actual Option %s Value %s" % (options[i][0], options_expect[i][3], match[0][0], match[0][1]))
                                    assert_true(str(options_expect[i][3]) in str(match[0][1]), "Options Configured and obtained are not Matching")

        client_mac = []
        acquired_ip = []

        for line in response.splitlines():
            # Search for MAC addresses in "discover sent" lines
            mac_match = re.search(r'DHCP discover sent\s+- Client MAC : (.*)', line)
            if mac_match:
                client_mac.append(mac_match.group(1))

            # Search for IPs in "Acquired IP" lines
            ip_match = re.search(r'Acquired IP: (\d+\.\d+\.\d+\.\d+)', line)
            if ip_match:
                acquired_ip.append(ip_match.group(1))

        clients = list(zip(acquired_ip, client_mac))
        if not static_ip:
            for client_ip in acquired_ip:
                self.verifyDhcpLeaseState(acuired_ip=client_ip, state='active')
        return clients

    def verifyDHCPReleasePackage(self, session, tg, interfaceNO, sessioninterface, mac = '', clients=[], static_ip=False):
        self.step.genStep("Verify DHCP release functionality")
        applianceCliToShell(session)
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("tcpdump -i %s -s 0 -w ~/222target.cap udp and port 67 and port 68 &" % sessioninterface)
        time.sleep(5)
        tg_config = self.get_tg_config(tg=tg, interface=interfaceNO)
        self.step.genStep("Initiate DHCP Release request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        response = tg['tgsess'].execute('./dhcp_clients.py -i eth%s  -r'%interfaceNO)
        assert_true("DHCP release sent" in response)

        for client_mac in clients:
            response = tg['tgsess'].execute(
                './dhtest -m %s -i eth%s -V -r -T 300' % (client_mac[1], interfaceNO))
        tg['tgsess'].execute('killall dhtest')
        time.sleep(5)
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 222target.cap -vvv")
        applianceShellToCli(session)
        #applianceShellToCli(session)
        assert_true("DHCP:RELEASE" in messResult or "Release" in messResult)

        '''
        for client_ip in clients:
            if not static_ip:
                self.verifyDhcpLeaseState(acuired_ip=client_ip[0], state='free')
        '''

    def verifyDHCPOptionsPackage(self, session, tg, interfaceNO, sessioninterface, options=[], options_check=True, options_expect=[],no_of_clients = 1, mac = ''):
        self.step.genStep("Verify DHCP Server functionality: Discover,Offer,Request,Ack")
        logger.info("interfaceNO:%s ****** tgInterface:%s " % (interfaceNO, self.tgInterface))
        applianceCliToShell(session)
        session.execute("killall tcpdump")
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap udp and port 67 and port 68 &" % sessioninterface)
        tg_config = self.get_tg_config(tg=tg, interface=interfaceNO)
        logger.info("tg_config:%s"%tg_config)
        if mac == "":
            mac = str(tg_config[0][0])

        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('./dhtest -m %s -i eth%s -V -T 300 -l 000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f202122232425262728292a2b2c2d2e2f303132333435363738393a3b3c3d3e3f404142434445464748494a4b4c4d4e4f505152535455565758595a5b5c5d5e5f60616263' % (str(mac), interfaceNO))
        # ./dhtest -m 00:0C:29:0E:21:49 -i eth1 -V -T 300
        response = tg['tgsess'].execute(
            './dhtest -m %s -i eth%s -V -T 300 -l 000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f202122232425262728292a2b2c2d2e2f303132333435363738393a3b3c3d3e3f404142434445464748494a4b4c4d4e4f505152535455565758595a5b5c5d5e5f60616263' % (str(mac), interfaceNO))
        tg['tgsess'].execute('killall dhtest')
        time.sleep(5)
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        logger.info("#####")
        self.step.genInfo(options)
        logger.info("#####")
        self.verifyDhcpServerMessage1(messResult, options, options_check, options_expect)
        self.verifyDhcpClientMessages(response)
        self.acquired_ip = re.findall(r'Acquired IP: (.*)', response)[0].strip()
        self.acquired_ip_list.append(self.acquired_ip)
        self.verifyDhcpLeaseState(acuired_ip=self.acquired_ip_list, state='active')
        # self.acquired_ip.append(self.acquired_ip)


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
        message = message.lower()
        if not is_renew:
            assert_true("discover" in message)
            assert_true("offer" in message)
        assert_true("request" in message)
        assert_true("ack" in message)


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

    def disableDHCPServer(self, json_data=None, interfaceNO=0):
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
        response = self.tgs[1]['tgsess'].execute("ifconfig %s" % InterfaceName)
        mac = re.findall(r'[HWaddr|ether] ([0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5})', response)[0]
        return mac.strip()

    def getDefaultRoute(self):
        response = self.tgs[1]['tgsess'].execute("ip route")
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

            self.tgs[1]['tgsess'].execute('killall dhtest')

            self.after()
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def verifyDhcpMessageWithTcpDump(self, messages, offered_ip):
        """
        verify dhcp messages with tcpdump
        :param messages: tcpdump file
        :param offered_ip: verify offered_ip in each dhcp messages
        :return:
        """
        self.step.genStep("Verify DHCP messaegs based on %s: Discover, Offer, Request, Ack" % offered_ip)
        discover_ips = []
        offer_ips = []
        request_ips = []
        ack_ips = []

        if self.beyond9010:
            detail_all = messages.split('proto UDP')
            for detail in detail_all:
                #logger.info(detail)
                if re.findall("DHCP-Message Option 53, length 1: Discover", detail):
                    #ips = re.findall("Requested-IP Option 50, length 4: (.*)", detail)[0].strip()
                    #discover_ips.append(ips)
                    logger.info('discover sent')

                if re.findall("DHCP-Message Option 53, length 1: Offer", detail):
                    ips = re.findall("Your-IP (.*)", detail)[0].strip()
                    offer_ips.append(ips)

                if re.findall("DHCP-Message Option 53, length 1: Request", detail):
                    ips = re.findall("Requested-IP Option 50, length 4: (.*)", detail)[0].strip()
                    request_ips.append(ips)

                if re.findall("DHCP-Message Option 53, length 1: ACK", detail):
                    ips = re.findall("Your-IP (.*)", detail)[0].strip()
                    ack_ips.append(ips)

        else:
            detail_all = messages.split('proto: UDP')
            for detail in detail_all:
                if re.findall("DHCP:DISCOVER", detail):
                    # <redacted-ip> found tcpdump messages sometimes no RQ info under Discover
                    #ips = re.findall("RQ:(.*)", detail)[0].strip()
                    #discover_ips.append(ips)
                    self.step.genInfo("Discover message sent")

                if re.findall("DHCP:OFFER", detail):
                    ips = re.findall("Your IP: (.*)", detail)[0].strip()
                    offer_ips.append(ips)

                if re.findall("DHCP:REQUEST", detail):
                    ips = re.findall("RQ:(.*)", detail)[0].strip()
                    request_ips.append(ips)

                if re.findall("DHCP:ACK", detail):
                    ips = re.findall("Your IP: (.*)", detail)[0].strip()
                    ack_ips.append(ips)

        #assert_true(offered_ip in discover_ips)
        #assert_true(offered_ip in offer_ips)
        assert_true(offered_ip in request_ips)
        assert_true(offered_ip in ack_ips)

        #self.step.genInfo("Discover message sent by: %s" % offered_ip)
        #self.step.genInfo("Offer message replied")
        self.step.genInfo("Request message sent by: %s" % offered_ip)
        self.step.genInfo("ACK message replied")

