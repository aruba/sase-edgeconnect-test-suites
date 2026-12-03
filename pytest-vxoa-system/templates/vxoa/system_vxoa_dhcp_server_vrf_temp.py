import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from testsuites.system.common.system_helpers import FlowsHelpers
import appliancehelper
import UpgradeAppliance
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re
from retry import retry
import ipaddress


class SystemVxoaDhcpServerVrfTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    DHCP Server VRF temp file
    author: sselvarajan
    """

    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.gmsrest = GmsRest()
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.tg_names = self.get_tgs(self.tb_components)
        self.tgs_info = createSpecificTgInfos(self.tg_names, params_match_rule='full')
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.segments = self.drive_data["all_segments"]
        self.label_ids = self.wan_labels.values()
        self.rangeStart = 100
        self.rangeEnd = 200
        self.lease = 1
        self.host = []
        self.ntpd = []
        self.staticIp = []
        self.staticMac = []
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.tg_ses = []
        for tg in self.tgs_info:
            self.tg_ses.append(tg['tgsess'])
        self.wanem_sess = createWanemCliSession(0)
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sp_names = [x['name'] for x in self.sps]
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        logger.info("Appliances: {}".format(self.appliances))
        self.nepk_list = self.getAllApplianceID(self.sps)
        self.step.genInfo("Completed Initial setup")
        self.beyond9010 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        self.beyond9030 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0390')))
        self.gms_beyond_9040 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.0.4')
        self.acl_name = "test_dhcp_relay"
        self.acl_config = [
            [10, 'any', 'permit']
        ]
        self.overlay_enable = True
        self.overlay_bonding_policy = 3
        self.overlay_cross_connect = False
        self.overlay_traffic_class = 1
        self.overlay_boost_traffic = False
        self.sp0_wan0_ip = self.getIntfIP(sess=self.spsessions[0], intf="wan0", cli_type='spcli')
        self.sp0_wan1_ip = self.getIntfIP(sess=self.spsessions[0], intf="wan1", cli_type='spcli')
        self.sp0_lan0_ip = self.getIntfIP(sess=self.spsessions[0], intf="lan0", cli_type='spcli')
        self.sp0_lan1_ip = self.getIntfIP(sess=self.spsessions[0], intf="lan1", cli_type='spcli')
        self.sp1_lan0_ip = self.getIntfIP(sess=self.spsessions[1], intf="lan0", cli_type='spcli')
        self.sp1_lan1_ip = self.getIntfIP(sess=self.spsessions[1], intf="lan1", cli_type='spcli')
        self.sp1_wan0_ip = self.getIntfIP(sess=self.spsessions[1], intf="wan0", cli_type='spcli')
        self.sp1_wan1_ip = self.getIntfIP(sess=self.spsessions[1], intf="wan1", cli_type='spcli')
        self.wanem_to_sp0 = self.getIntfIP(sess=self.wanem_sess, intf="eth1", cli_type='tgcli')
        self.wanem_to_sp1 = self.getIntfIP(sess=self.wanem_sess, intf="eth2", cli_type='tgcli')
        self.tga_eth1 = self.getIntfIP(sess=self.tg_ses[0], intf="eth1", cli_type='tgcli')
        self.tga_eth2 = self.getIntfIP(sess=self.tg_ses[0], intf="eth2", cli_type='tgcli')
        self.tgb_eth1 = self.getIntfIP(sess=self.tg_ses[1], intf="eth1", cli_type='tgcli')
        self.tgb2_eth1 = self.getIntfIP(sess=self.tg_ses[2], intf="eth1", cli_type='tgcli')
        self.dhcp_client = self.tgs_info[0]
        # self.dhcp_servers = [self.tgs_info[1], self.tgs_info[2]]
        self.mg_subnet = "%s0.0" % re.findall(r'\d+\.\d+\.', self.wanem_to_sp0)[0]
        self.laninterfaceNo = [0, 3]
        self.step.genInfo("Template file setup completed!")
        self.init()# Testcase specific init will override this

    def getIntfIP(self, sess, intf, cli_type='spcli'):
        self.step.genInfo("Get %s interface IP" % intf)
        if cli_type == "spcli":
            intf_detail = sess.execute('show interface %s brief'% intf)
            intf_ip = re.search('[IP | IPv4] address:\s+(\d+.\d+.\d+.\d+)', intf_detail).group(1)
        else:
            intf_detail = sess.execute('ifconfig %s' % intf)
            intf_ip = re.search('inet\s+(\d+.\d+.\d+.\d+)\s+netmask', intf_detail).group(1)
        return intf_ip

    def Update_vrf_deployment(self, session, interface, vrf, vrf_zone_id=None, sub_interface=False, **kwargs):
        vlan = kwargs.get("vlan", None)
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, session)
        if vrf_zone_id == None:
            vrf_zone = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
            zone_id = vrf_zone[str(vrf)]["0"]["id"]
        else:
            zone_id = vrf_zone_id
        for i in json_data["modeIfs"]:
            if i["ifName"] == interface and sub_interface is False:
                logger.info(i["applianceIPs"][0]["vrf"])
                for j in i["applianceIPs"]:
                    j["vrf"] = vrf
                    j["zone"] = zone_id
            elif i["ifName"] == interface and sub_interface is True:
                for j in i["applianceIPs"]:
                    if ("vlan" in j.keys()) and (str(j["vlan"]) == str(vlan)):
                        j["vrf"] = vrf
                        j["zone"] = zone_id
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, session)
        time.sleep(5)

    def get_tgs(self, tb_data):
        """
        To get the TGs present in the testbed json
        """
        tgs = []
        for dev in tb_data.keys():
            if tb_data[dev]['role'] == "tgcli":
                tgs.append(tb_data[dev]['name'])
        return tgs

    def getAllApplianceID(self, sps):

        ids = []
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for sp in sps:
            mgmt_ip = sp['mgmt_addr']
            for app in appliances:
                if mgmt_ip == app['IP']:
                    ids.append(app['id'])
                    break
        nepk_list = ids
        self.step.genInfo("Appliance Nepk ids are {}.".format(nepk_list))
        return nepk_list

    def enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

    def configure_sub_interface(self, nepk, interface, ip, count, vlan_id_start, **kwargs):
        dhcp = kwargs.get("dhcp", False)
        dep_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk)
        new_interfaces = []
        vlans = []
        for data in dep_data["modeIfs"]:
            if data["ifName"] == interface:
                val = dep_data["modeIfs"].index(data)
                for i in range(vlan_id_start, vlan_id_start + count):
                    new_ip = ip.replace(re.split("\.", ip)[1], str(i))
                    vlan = str(i)
                    data = {
                        "ip": new_ip,
                        "mask": "24",
                        "vlan": vlan,
                        "subif": None,
                        "wanNexthop": "",
                        "wanSide": False if interface.startswith("lan") else True,
                        "lanSide": False if interface.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": "",
                        "maxBW": {},
                        "zone": 0,
                        "comment": "",
                        "version": 4,
                        "vrf": 0,
                        "proxy_arp": False
                        }
                    if dhcp:
                        dhcp_data = {"dhcpd": {
                            "type": "server",
                            "server": {
                                "prefix": str(ipaddress.ip_network(new_ip+"/"+data["mask"], strict=False)),
                                "ipStart": re.sub(r"\.\d+$", "."+str(self.rangeStart), new_ip),
                                "ipEnd": re.sub(r"\.\d+$", "."+str(self.rangeEnd), new_ip),
                                "gw": [new_ip],
                                "dns": [],
                                "ntpd": [],
                                "netbios": [],
                                "netbiosNodeType": "B",
                                "maxLease": "1",
                                "defaultLease": "1",
                                "options": {},
                                "host": {},
                                "mask": "",
                                "startOffset": "",
                                "endOffset": "",
                                "defGwEnable": False
                            },
                            "relay": {
                                "dhcpserver": [],
                                "option82": False,
                                "option82_policy": "append"
                            }
                        }}
                        data.update(dhcp_data)
                    dep_data["modeIfs"][val]["applianceIPs"].append(data)
                    new_interfaces.append(interface+"."+vlan)
                    vlans.append(vlan)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk, dep_data)
        return new_interfaces, vlans

    def ConfigVlanOnTG(self, tg, interface_name, num, start):
        for vlan in range(start, start + num):
            self.step.genInfo("Add vlan: %s.%d" %(interface_name, vlan))
            tg.execute("ip link add link %s name %s.%d type vlan id %d" % (interface_name, interface_name, vlan, vlan))
            tg.execute("ip link set dev %s.%d up" % (interface_name, vlan))

    def remove_vlan_in_tg(self, tg, interface_name, num, start):
        for vlan in range(start, start + num):
            self.step.genInfo("Delete vlan: %s.%d" %(interface_name, vlan))
            tg.execute("ip link del %s.%d" % (interface_name, vlan))

    @retry(Exception, delay=15, tries=10)
    def verify_dhcp_assignment(self, tg, mac, interface, server_ip, **kwargs):
        """
        Send DHCP client req using dhtest and verify
        """
        expected_ip = kwargs.get("expected_ip", "")
        host_name = kwargs.get("host_name", "")
        tg['tgsess'].execute('clear')
        tg['tgsess'].execute('cd /root/dhtest-master/')
        if host_name == "":
            response = tg['tgsess'].execute("./dhtest -m {} -i {} -T 5 -V".format(mac, interface))
        else:
            response = tg['tgsess'].execute("./dhtest -h {} -m {} -i {} -T 5 -V".format(host_name, mac, interface))
        tg['tgsess'].execute('killall dhtest')
        if "DHCP offer received" not in response:
            raise Exception("DHCP offer not received.")
        if "DHCP server  - {}".format(str(server_ip)) not in response:
            raise Exception("DHCP server -{} is not found in response".format(server_ip))
        received_ip = re.search("DHCP offered IP from server - (\d+\.\d+\.\d+\.\d+)", response).group(1)
        self.step.genInfo("DHCP assignment verification successful for the server {}. \n "
                          "DHCP offered IP is: {}".format(server_ip, received_ip))
        if expected_ip != "":
            if received_ip == expected_ip:
                self.step.genInfo("Static IP assignment verification success")
            else:
                raise Exception("Static IP assignment verification failed")
        return received_ip

    def setupDHCPServer(self, json_data=None, interfaceNO=0, gw="", rangeStart=30, rangeEnd=40,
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
                re.split(r'\.', gw)[0:3]) + prefix
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["prefix"] = prefix

        if rangeStart != "":
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = '.'.join(
                re.split(r'\.', gw)[0:3]) + "." + str(rangeStart)
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = '.'.join(
                re.split(r'\.', gw)[0:3]) + "." + str(rangeEnd)
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = ""
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = ""

        if self.beyond9030:
            j = 0
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"] = {}
            for i in ip_pool_range:
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"][j] = {}
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"][j]["start"]  = '.'.join(
                    re.split(r'\.', gw)[0:3]) + "." + str(i[0])
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"][j]["end"] = '.'.join(
                    re.split(r'\.', gw)[0:3]) + "." + str(i[1])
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
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["maxLease"] = lease
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["defaultLease"] = lease

        if appliance_post:
            validate = appliancePost(RestURL.DEPLOYMENT_VALIDATE, json_data)
        else:
            validate = postGmsRestSession(GmsRestURL.DEPLOYMENT_VALIDATE_NEPK % nepk, json_data)
            self.step.genInfo("%s" % validate)
            assert_true(not validate['err'])

        self.step.genInfo("%s" % validate)
        if expect_error:
            if re.search(r"DHCP server must have at leaset one IP Pool", validate['err']):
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
