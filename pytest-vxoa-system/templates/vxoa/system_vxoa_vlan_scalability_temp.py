from api.common.apmgm_dependency import *
import copy
from testsuites.system.common.system_helpers import DhcpHelpers
from testsuites.system.common.system_helpers import ChangeApplianceModeHelpers
from api.common.vrcli import *
from api.common.appliancecli import *
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
import lab_credentials

class SystemVxoaVLANScalabilityTemp(SystemVxoaTemp, DhcpHelpers, ChangeApplianceModeHelpers):
    """
    Steps of this template:
    This testbed uses wan1 as saas testing, so we make wan1 on spa and spb unconnect during installation. wan1 is connected to management network.
    author: ytan
    """
    #Overload the 'init' method to initialize variable
    def init(self):
        pass

    #Overlay the 'before' method to do some pre-setup
    def before(self):
        self.vrs = createSpecificVRInfo(["autovls-vr2"])
    
    #Overload the 'configTgNetwork' method to configure network settings on TG
    def configTgNetwork(self):
        pass
    
    #Overload the 'configTgNetwork' method to restore network settings on TG
    def restoreTgNetwork(self):
        for tg in self.tgs:
            self.removeAllVlansOnInterface(tg["tgsess"], interface_name="eth1")
            self.removeAllVlansOnInterface(tg["tgsess"], interface_name="eth2")
            self.removeAllVlansOnInterface(tg["tgsess"], interface_name="eth3")
            tg["tgsess"].execute("service network restart")
        if hasattr(self, 'wanemsession'):
            self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth1")
            self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")
            self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth3")
            self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth4")
        if hasattr(self, 'vrs'):
            self.vrs = createSpecificVRInfo(["autovls-vr2"])
            self.unConfigVLANOnVR(self.vrs[0]['vr_sess'], num=100, start=2, interface_name="GigabitEthernet2")
            self.unConfigVLANOnVR(self.vrs[0]['vr_sess'], num=100, start=131, interface_name="GigabitEthernet3")
    
    #Overload the 'after' method to exeucte steps after testing
    def after(self):
        pass

    def restoreInterfaces(self, spsessions, sps):
        """
        Restore interfaces on both appliances with init config
        spsessions: sessions for both appliances
        sp: nodes info for both appliances
        """
        for i,spsession in enumerate(spsessions):
            cmds = [x for x in sps[i]['init_script'].split('\r\n') if 'system router' in x or 'system routing' in x]
            list(map(lambda x: spsession.execute('no system router rtr%s' % x), list(range(1,5))))
            list(map(lambda x: spsession.execute(x,timeout=300), cmds))
            spsession.execute('write memory')
        time.sleep(60)

    def configNetworkWan1OnECVA(self, state="connect", host_name="autovls-ecva"):
        """[root@Jumpbox-ESXi:~] vim-cmd vmsvc/getallvms
    Vmid        Name                               File                               Guest OS         Version            Annotation
    1      Snehal-Jumpbox    [datastore1] Snehal-Jumpbox/Snehal-Jumpbox.vmx     windows9_64Guest       vmx-11
    10     autovls-wanem     [datastore1] autovls-wanem/autovls-wanem.vmx       other26xLinux64Guest   vmx-08
    11     autovls-ecva      [datastore1] autovls-ecva/autovls-ecva.vmx         other26xLinux64Guest   vmx-14    Ecorg Systems ECV
    12     autovls-ecvb      [datastore1] autovls-ecvb/autovls-ecvb.vmx         other26xLinux64Guest   vmx-14    Ecorg Systems ECV
    13     autovls-ecvc      [datastore1] autovls-ecvc/autovls-ecvc.vmx         other26xLinux64Guest   vmx-14    Ecorg Systems ECV    """
        v_ip = self.tb_para["vSphere"]
        vmware_sess = session.Traffic_Generator({'mgmt_addr': v_ip, 'login': "root", 'password': lab_credentials.get('root_password')})
        output = vmware_sess.execute("vim-cmd vmsvc/getallvms | grep '%s'" % host_name)
        vid = output.splitlines()[-1].split()[0]
        self.step.genInfo("VM guest id is %s" % vid)
        if state == "connect":
            # [root@Jumpbox-ESXi:~] vim-cmd vmsvc/device.getdevices 11
            # get network interface wan1 id: 4003
            vmware_sess.execute("vim-cmd vmsvc/device.connection %s 4003 1" % vid)
        else:
            vmware_sess.execute("vim-cmd vmsvc/device.connection %s 4003 0" % vid)
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps_name = ['a', 'b', 'c']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = []
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        for i, sps in enumerate(self.sps):
            try:
                session = ApplianceSession(sps)
            except Exception as e:
                self.step.genInfo("Connect appliance error: %s" % e.message)
                self.step.genInfo("Reset deployment to reconnect")
                self.restoreDeployment(appliance=[i])
                time.sleep(20)
                session = ApplianceSession(sps)
            finally:
                pass
            self.spsessions.append(session)

        # self.spsessions = map(lambda x: ApplianceSession(x), self.sps)
        self.tg_names=[]
        self.tgs=[]
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        sys_info = getSystemInfo(self.spsessions[2])
        if sys_info['System Mode'] !='router-inline':
            tgs = createSpecificTgInfos(["autovls-tgb"], 'full')
            self.changeApplianceTo(spsession=self.spsessions[2], tgsession=tgs[0]['tgsess'], dest_mode="inline")

        # self.restoreDeployment(appliance=[0, 1, 2])
        self.restoreInterfaces(self.spsessions, self.sps)
        for i in range(3):
            output = self.spsessions[i].execute("show system")
            if "REBOOT REQUIRED" in output:
                self.reboot_appliance(self.spsessions[i])
                time.sleep(20)
                self.spsessions[i] = ApplianceSession(self.sps[i])

        self.spsessions[1].execute(("interface lan0 vrrp 10 ip " + lab_credentials.get('ip_1420')))
        self.spsessions[1].execute("interface lan0 vrrp 10 priority 128")
        self.spsessions[2].execute(("interface lan0 vrrp 10 ip " + lab_credentials.get('ip_1420')))
        self.spsessions[2].execute("interface lan0 vrrp 10 priority 120")
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        self.init()
        self.spsessions[0].execute(("no subnet " + lab_credentials.get('ip_1412') + "/24 interface lan0 "))
        self.spsessions[0].execute(("subnet " + lab_credentials.get('ip_1412') + "/24 nexthop " + lab_credentials.get('ip_1411') + " interface lan0"))
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))
        self.beyond8210 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))
        self.beyond9100 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0402')))
        if self.beyond9100:
            self.sh_route_cmd = "show management route"
        else:
            self.sh_route_cmd = "show ip route"
        for i in range(3):
            configLocalSubnetsSharing(self.spsessions[i], status="enable", side='both')
            self.spsessions[i].execute(self.sh_route_cmd)

        self.max_vlan = 70

        self.version = getApplianceVersion(self.spsessions[1], ret='full')

        v_ip = self.tb_para["vSphere"]

        self.network_ip_list = v_ip.split(".")
        self.network_ip_list[3] = "0"
        self.network_ip = ".".join(self.network_ip_list)

        self.step.genInfo("Network IP:%s" % self.network_ip)
        self.network_ip_list[3] = "1"
        self.network_gw_ip = ".".join(self.network_ip_list)
        self.step.genInfo("Network GW IP:%s" % self.network_gw_ip)
        self.zone_id = 1



    def systemVxoaVLANScalabilityTemp(self):
        self.before()
        self.after()

    def configureVLANOnTGWanEM(self, session, num=50, start=131, interface_name="eth1", target="wanem"):
        self.removeAllVlansOnInterface(session, interface_name=interface_name)
        for i in range(start, start + num):
            if target == "wanem":
                ip = 1
            else:
                ip = 20
            session.execute("ip link add link %s name %s.%d type vlan id %d" % (interface_name, interface_name, i, i))
            session.execute(("ifconfig %s.%d 10.21.%d.%d netmask 255.255.255.0") % (interface_name, i, i, ip))

    def deleteAcl(self, spsession):
        deleteRoutePolicies(spsession)
        cliRet = spsession.execute('show access-list')
        cliList = cliRet.split('\r\n')
        for line in cliList:
            line_strip = line.strip()
            if line_strip.startswith("ACL"):  # strings with space are not ACL's
                spsession.execute('no access-list {}'.format(line_strip.split()[1]))
            time.sleep(2)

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

    def reboot_appliance(self, spsession, force=True):
        self.step.genStep("Reboot appliance.")
        if not force:
            output = spsession.execute("show system")
            if "REBOOT" in output:
                pass
            elif "Unsaved" in output:
                spsession.execute("wr m")
                return
        spsession.execute("wr m")
        spsession.execute("reboot noconfirm")
        session.waitForAppliancesToReboot([spsession])
        spsession.close()
        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)

    def configureSubInterfaceFromApplianceBridge(self, json_data, interface_name="wan0", num=100, start=131, appliance_name="spc"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                # mIf["applianceIPs"][0]["label"] = self.wan_labels[self.drive_data['wan_labels'][0]]
                for i in range(start, start + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    vlan_next = "10.21.%d.1" % i
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next if interface_name.startswith("bvi") else "",
                        "wanSide": False if interface_name.startswith("bvi") else True,
                        "lanSide": False if interface_name.startswith("bvi") else True,
                        "dhcp": False,
                        "brifs": {
                            "wan0": {
                                "label": self.wan_labels["MPLS" + str(i-1)],
                                "harden": 0,
                                "lanSide": False,
                                "wanSide": True,
                                "behindNAT": "none",
                                "maxBW": {
                                    "outbound": "2000"
                                },
                                "zone": 0,
                                "comment": ""
                            },
                            "lan0": {
                                "label": "",
                                "harden": 0,
                                "lanSide": True,
                                "wanSide": False,
                                "behindNAT": "none",
                                "zone": 0
                            }
                        }
                    }
                    mIf["applianceIPs"].append(subInterface_data)
            elif mIf['ifName'] == "lan0":
                mIf["applianceIPs"][0]["label"] = self.lan_labels[self.drive_data['lan_labels'][0]]
        self.step.genInfo("Add total vlan number: %d" % num)
        self.step.genInfo(json.dumps(json_data))
        new_data = {}
        for key_name in json_data:
            if key_name in ["sysConfig","modeIfs", "dpRoutes"]:
                new_data[key_name] = json_data[key_name]
                if key_name == "modeIfs":
                    try:
                        self.step.genInfo("Change inbound value!")
                        json_data["modeIfs"][0]["applianceIPs"][0]["brifs"]["wan0"]["maxBW"]["inbound"] = "2000"
                    except Exception as e:
                        pass
        self.step.genInfo(json.dumps(new_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, new_data, self.sps[1] if appliance_name.startswith("spb") else self.sps[0])
        return ret

    def getFlowDetailRestByIPs(self, col=17, val='2401', ips=[], other_app='no'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows=[]
        if len(ips) == 0:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower()]
        else:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower() and sorted([str(x[9]), str(x[16])]) == sorted(ips)]
        details = {}
        for flow in flows:
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def removeAllVlansOnInterface(self, session, interface_name="eth1"):
        output = session.execute('ifconfig | grep "%s\."' % interface_name).splitlines()
        if len(output) > 0:
            for line in output:
                fields = line.split(":")
                if len(fields) > 1 and fields[0].startswith("%s." % interface_name):
                    self.step.genInfo("Will remove vlan %s" % fields[0])
                    session.execute("ip link delete %s" % fields[0])

    def tearDown_Case(self):
        pass

    def configVLANOnVR(self, session, num=100, start=131, interface_name="GigabitEthernet3"):
        self.step.genStep("Config VLAN on VR")
        session.execute('conf t')
        for vlan_id in range(start, start + num):
            vlan_name = "%s.%d" % (interface_name, vlan_id)
            vlan_ip = "10.21.%d.254" % vlan_id
            session.execute('no interface %s' % vlan_name)
            session.execute('interface %s' % vlan_name)
            # NOTE: make sure to execute 'encapsulation dot1Q ...' before the 'ip address ...'
            session.execute('encapsulation dot1Q %s' % vlan_id)
            session.execute('no shut')
            session.execute(('ip address %s 255.255.255.0') % vlan_ip)
            session.execute('exit')
        session.execute('end')
        session.execute('write mem')
        time.sleep(10)
        session.execute("term len 0")
        ret = session.execute('show run | section interface %s' % interface_name)
        self.step.genInfo("\r\n" + ret + "\r\n")

    def unConfigVLANOnVR(self, session, num=100, start=131, interface_name="GigabitEthernet3"):
        self.step.genStep("Config VLAN on VR")
        session.execute('conf t')
        for vlan_id in range(start, start + num):
            vlan_name = "%s.%d" % (interface_name, vlan_id)
            session.execute('no interface %s' % vlan_name)
        session.execute('exit')
        session.execute('end')
        session.execute('write mem')
        time.sleep(10)
        session.execute("term len 0")
        ret = session.execute('show run | section interface %s' % interface_name)
        self.step.genInfo("\r\n" + ret + "\r\n")

    def changeApplianceMode(self, sps_num=None, tgsession=None, dest_mode="inline"):
        current_system_mode = getSystemMode(self.spsessions[sps_num])
        self.step.genInfo("Current system mode: %s" % current_system_mode)

        self.step.genStep("Change %s to %s mode before testing" % (self.sp_names[sps_num], dest_mode))
        self.changeApplianceTo(spsession=self.spsessions[sps_num], tgsession=tgsession, dest_mode=dest_mode)
        session.waitForAppliancesToReboot([self.spsessions[sps_num]])
        self.step.genStep("Wait 30 seconds to reboot %s" % self.sp_names[sps_num])
        time.sleep(30)
        self.step.genStep("Regain appliance session")
        self.spsessions[sps_num].close()
        self.spsessions[sps_num] = ApplianceSession(self.sps[sps_num])

        sys_mode = getSystemMode(self.spsessions[sps_num])
        self.step.genInfo("Current system mode: %s, expected system mode: %s" % (sys_mode, dest_mode))
        assert_true(dest_mode in sys_mode, 'Switch to %s failed' % dest_mode)

    def configVLANZoneAllowAll(self):
        zones_data = getGmsRestSession(GmsRestURL.ZONES)
        self.step.genInfo("Zone data: {}".format(zones_data))
        self.zone_id = list(zones_data.keys())[0]
        map_id = "{}_0".format(self.zone_id)     # user configure zone + default zone
        smap = {
            "data": {
                "map1": {
                    map_id: {
                        "prio": {
                            "10": {
                                "match": {
                                    "acl": ""
                                },
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable"
                                },
                                "comment": "",
                                "gms_marked": False,
                                "set": {
                                    "action": "allow"
                                }
                            }
                        }
                    }
                }
            },
            "options": {
                "merge": False,
                "templateApply": False
            }
        }
        ret = appliancePostBySp(RestURL.SECURITY_MAPS, smap, self.sps[2])
        self.step.genInfo(ret)

    def configBGPVR(self, session, neighbor=None, asn=0):
        """
        router bgp 20
        bgp log-neighbor-changes
        redistribute connected
        redistribute static
        neighbor <redacted-ip> remote-as 20
        """
        session.execute("configure terminal")
        session.execute("router bgp %d" % asn)
        session.execute("bgp log-neighbor-changes")
        session.execute("redistribute connected")
        session.execute("redistribute static")
        session.execute("neighbor %s remote-as %d" % (neighbor, asn))
        session.execute("end")
        session.execute("write")

    def configBGPAppliance(self, session, router_id=(lab_credentials.get('ip_1410')), neighbor=None, asn=0, remote_asn=20, interface="lan0", metric=50):
        """
           bgp asn 20
           bgp enable
           bgp neighbor <redacted-ip> inbound-med 80
        no bgp neighbor <redacted-ip> next-hop-self enable
           bgp neighbor <redacted-ip> remote-as 20 branch
           bgp router-id <redacted-ip>
        """
        session.execute("bgp asn %d" % asn)
        if self.beyond8200:
            session.execute("bgp neighbor %s inbound-med %d" % (neighbor, metric))
            session.execute("bgp neighbor %s local-interface %s" % (neighbor, interface))
        if self.beyond8210:
            session.execute("bgp neighbor %s remote-as %d" % (neighbor, remote_asn))
            self.configRouting821(session)
            session.execute("bgp neighbor %s route-map route_map_bgp_inbound inbound" % neighbor)
            session.execute("bgp neighbor %s route-map route_map_bgp_outbound outbound" % neighbor)
        else:
            session.execute("bgp neighbor %s remote-as %d branch" % (neighbor, remote_asn))
        session.execute("bgp router-id %s" % router_id)
        session.execute("wr m", timeout=50)
        session.execute("bgp enable", timeout=50)

    def configRouting821(self, session):
        # session.execute("rtmap route_map_bgp_inbound 10 enable")
        session.execute("internal set modify - /cn/routing/rtmap/config/map/route_map_bgp_inbound/map_type value string bgp-inbound")
        session.execute("internal set modify - /cn/routing/rtmap/config/map/route_map_bgp_outbound/map_type value string bgp-outbound")
        session.execute("rtmap route_map_bgp_inbound 10 match matchstr src_proto:bgp")
        session.execute("rtmap route_map_bgp_inbound 10 set setstr action:permit")
        # session.execute("rtmap route_map_bgp_outbound 10 enable")
        session.execute("rtmap route_map_bgp_outbound 10 match matchstr src_proto:local")
        session.execute("rtmap route_map_bgp_outbound 10 set setstr action:permit")
        # session.execute("rtmap route_map_bgp_outbound 20 enable")
        session.execute("rtmap route_map_bgp_outbound 20 match matchstr src_proto:subshare")
        session.execute("rtmap route_map_bgp_outbound 20 set setstr action:permit")
        # session.execute("rtmap route_map_bgp_outbound 30 enable")
        session.execute("rtmap route_map_bgp_outbound 30 match matchstr src_proto:bgp")
        session.execute("rtmap route_map_bgp_outbound 30 set setstr action:permit")
        # session.execute("rtmap route_map_bgp_outbound 40 enable")
        session.execute("rtmap route_map_bgp_outbound 40 match matchstr src_proto:ss-bgp")
        session.execute("rtmap route_map_bgp_outbound 40 set setstr action:permit")
        # session.execute("rtmap route_map_bgp_outbound 50 enable")
        session.execute("rtmap route_map_bgp_outbound 50 match matchstr src_proto:ss-ospf")
        session.execute("rtmap route_map_bgp_outbound 50 set setstr action:permit")
        session.execute("wr m")

    def unConfigBGPVR(self, session, asn=0):
        """
        no router bgp 20
        """
        session.execute("configure terminal")
        session.execute("no router bgp %d" % asn)
        session.execute("end")
        session.execute("write")

    def unConfigBGPAppliance(self, session):
        """
           bgp asn 20
           bgp enable
           bgp neighbor <redacted-ip> inbound-med 80
        no bgp neighbor <redacted-ip> next-hop-self enable
           bgp neighbor <redacted-ip> remote-as 20 branch
           bgp router-id <redacted-ip>
        """
        outputs = session.execute("show bgp neighbors").splitlines()
        for line in outputs:
            if line.strip().startswith("10.") or line.strip().startswith("0."):
                ip = line.strip().split()[1]
                session.execute("no bgp neighbor %s" % ip)

        session.execute("bgp disable", timeout=50)
        session.execute("wr m", timeout=50)

    def getBGPLeannedonAppliance(self, learn_from=(lab_credentials.get('ip_1411'))):
        ips = []
        lines = []
        if learn_from == "":
            learn_from = "BGP" #LRN_BGP, ADV_BGP
        for i in range(100):
            output = self.spsessions[0].execute("show subnet bgp")
            lines = output.splitlines()
            if len(lines) < 15:
                time.sleep(5)
                continue
            else:
                self.step.genInfo(output)
                break
        for line in lines:
            if line.strip().startswith("1") and learn_from in line:
                fields = line.strip().split()
                if len(fields) > 6:
                    ips.append(fields[0])
        return ips

    def getBGPLeannedonVR(self, learn_from=(lab_credentials.get('ip_1410'))):
        ips = []
        lines = []
        lines_avail = []
        self.vrs[0]['vr_sess'].execute("term len 0")
        for i in range(20):
            output = self.vrs[0]['vr_sess'].execute("show bgp all")
            lines = output.splitlines()
            lines_avail = []
            for line in lines:
                if line.strip().startswith("* >") or line.strip().startswith("* i"):
                    lines_avail.append(line)
            if len(lines_avail) >= 100:
                break
            else:
                time.sleep(5)

        for line in lines_avail:
            if line.strip().startswith("* i") and learn_from in line:
                fields = line.strip().split()
                if len(fields) > 6:
                    ips.append(fields[2])
        return ips

    def restoreDeployment(self, appliance=[]):
        deployments = [{"sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000",
                                      "maxInBWEnabled": False, "maxInBW": "", "useMgmt0": False,
                                      "propagateLinkDown": False, "singleBridge": False, "inline": True,
                                      "license": {"ecMini": False, "ecPlus": False, "ecBoost": True, "ecBoostBW": 4000,"ecTier": "","ecTierBW": 0},
                                      "haIf": ""}, "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan",
                                                                "applianceIPs": [
                                                                    {"ip": (lab_credentials.get('ip_1410')), "mask": "24", "subif": None,
                                                                     "wanNexthop": (lab_credentials.get('ip_1411')), "wanSide": False,
                                                                     "lanSide": True, "dhcp": False, "harden": 0,
                                                                     "behindNAT": "none", "label": "", "maxBW": {},
                                                                     "zone": 0, "comment": ""}]},
                                                               {"devNum": "rtr4", "ifName": "lan2", "ifSide": "lan",
                                                                "applianceIPs": [
                                                                    {"ip": (lab_credentials.get('ip_1441')), "mask": "24", "subif": None,
                                                                     "wanNexthop": "", "wanSide": False,
                                                                     "lanSide": True, "dhcp": False, "harden": 0,
                                                                     "behindNAT": "none", "label": "", "maxBW": {},
                                                                     "zone": 0, "comment": ""}]},
                                                               {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan",
                                                                "applianceIPs": [
                                                                    {"ip": (lab_credentials.get('ip_1406')), "mask": "24", "subif": None,
                                                                     "wanNexthop": (lab_credentials.get('ip_1408')), "wanSide": True,
                                                                     "lanSide": False, "dhcp": False, "harden": 0,
                                                                     "behindNAT": "none", "label": "",
                                                                     "maxBW": {"outbound": "4000"}, "zone": 0,
                                                                     "comment": ""}]},
                                                               {"devNum": "rtr3", "ifName": "wan2", "ifSide": "wan",
                                                                "applianceIPs": [
                                                                    {"ip": (lab_credentials.get('ip_1403')), "mask": "24", "subif": None,
                                                                     "wanNexthop": (lab_credentials.get('ip_1402')), "wanSide": True,
                                                                     "lanSide": False, "dhcp": False, "harden": 0,
                                                                     "behindNAT": "none", "label": "",
                                                                     "maxBW": {"outbound": "4000"}, "zone": 0,
                                                                     "comment": ""}]}], "dpRoutes": []},
                       {"sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000",
                                      "maxInBWEnabled": False, "maxInBW": "", "useMgmt0": False,
                                      "propagateLinkDown": False, "singleBridge": False, "inline": True,
                                      "license": {"ecMini": False, "ecPlus": False, "ecBoost": True, "ecBoostBW": 4000, "ecTier": "","ecTierBW": 0},
                                      "haIf": ""}, "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan",
                                                                "applianceIPs": [
                                                                    {"ip": (lab_credentials.get('ip_1421')), "mask": "24", "subif": None,
                                                                     "wanNexthop": "", "wanSide": False,
                                                                     "lanSide": True,
                                                                     "dhcp": False, "harden": 0, "behindNAT": "none",
                                                                     "label": "", "maxBW": {}, "zone": 0,
                                                                     "comment": ""}]},
                                                               {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan",
                                                                "applianceIPs": [
                                                                    {"ip": (lab_credentials.get('ip_1416')), "mask": "24", "subif": None,
                                                                     "wanNexthop": (lab_credentials.get('ip_1415')), "wanSide": True,
                                                                     "lanSide": False, "dhcp": False, "harden": 0,
                                                                     "behindNAT": "none", "label": "",
                                                                     "maxBW": {"outbound": "4000"}, "zone": 0,
                                                                     "comment": ""}]}], "dpRoutes": []},
                       {"sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000",
                                      "maxInBWEnabled": False, "maxInBW": "", "useMgmt0": False,
                                      "propagateLinkDown": False, "singleBridge": False, "inline": True,
                                      "license": {"ecMini": False, "ecPlus": False, "ecBoost": True, "ecBoostBW": 4000, "ecTier": "", "ecTierBW": 0},
                                      "haIf": ""}, "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan",
                                                                "applianceIPs": [
                                                                    {"ip": (lab_credentials.get('ip_1422')), "mask": "24", "subif": None,
                                                                     "wanNexthop": "", "wanSide": False,
                                                                     "lanSide": True,
                                                                     "dhcp": False, "harden": 0, "behindNAT": "none",
                                                                     "label": "", "maxBW": {}, "zone": 0,
                                                                     "comment": ""}]},
                                                               {"devNum": "rtr3", "ifName": "lan1", "ifSide": "lan",
                                                                "applianceIPs": [
                                                                    {"ip": (lab_credentials.get('ip_1436')), "mask": "24", "subif": None,
                                                                     "wanNexthop": "", "wanSide": False,
                                                                     "lanSide": True,
                                                                     "dhcp": False, "harden": 0, "behindNAT": "none",
                                                                     "label": "", "maxBW": {}, "zone": 0,
                                                                     "comment": ""}]},
                                                               {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan",
                                                                "applianceIPs": [
                                                                    {"ip": (lab_credentials.get('ip_1434')), "mask": "24", "subif": None,
                                                                     "wanNexthop": (lab_credentials.get('ip_1431')), "wanSide": True,
                                                                     "lanSide": False, "dhcp": False, "harden": 0,
                                                                     "behindNAT": "none", "label": "",
                                                                     "maxBW": {"outbound": "4000"}, "zone": 0,
                                                                     "comment": ""}]},
                                                               {"devNum": "rtr4", "ifName": "wan1", "ifSide": "wan",
                                                                "applianceIPs": [
                                                                    {"ip": (lab_credentials.get('ip_1439')), "mask": "24", "subif": None,
                                                                     "wanNexthop": (lab_credentials.get('ip_1438')), "wanSide": True,
                                                                     "lanSide": False, "dhcp": False, "harden": 0,
                                                                     "behindNAT": "none", "label": "",
                                                                     "maxBW": {"outbound": "4000"}, "zone": 0,
                                                                     "comment": ""}]}], "dpRoutes": []}
                       ]
        for i in appliance:
            appliancePostBySp(RestURL.DEPLOYMENT, deployments[i], self.sps[i])

    def checkRestoreWan1(self, spsess):
        output = spsess.execute("show interfaces wan1 brief")
        dhcp_ip = '.'.join(self.tb_para["ecvb-wan1-ip"].split(".")[:3])  # "10.81.68"
        if dhcp_ip in output:
            self.step.genInfo("wan1 has ip address")
        else:
            self.step.genInfo("wan1 has no ip address, Configure static ip for it")
            spsess.execute("no system router rtr3 dhcp")
            spsess.execute(("system router rtr3 ip {}.159/24 nexthop " + lab_credentials.get('ip_2179') + " vlan 0").format(dhcp_ip))
            spsess.execute("system router rtr3 ip {}.159 outbound-max-bw 4000".format(dhcp_ip))
            spsess.execute("system router rtr3 ip {}.159 security-mode 3".format(dhcp_ip))
            spsess.execute("system router rtr3 ip {}.159 label 3".format(dhcp_ip))
            spsess.execute("interface wan1 ip address {}.159/24".format(dhcp_ip))
            spsess.execute("wr m")
            spsess.execute("show interfaces wan1 brief")

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.restoreTgNetwork()
            self.after()
            self.tearDown_Case()
            for i in range(len(self.spsessions)):
                self.spsessions[i].execute(self.sh_route_cmd)
            self.step.genInfo("Restore configuration for tg.")
            list(map(lambda x: x.close(), self.spsessions))
            self.tgs[0]["tgsess"].execute("kill -9 `ps -ef | grep -e ping -e iperf | grep -v color | awk '{print $2}'`")
            if len(self.tgs) > 0:
                clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)